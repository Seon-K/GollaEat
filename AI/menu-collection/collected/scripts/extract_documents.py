"""Read official PDF tables, public API XML and visually transcribed image evidence."""
import json,re,hashlib
from lxml import etree,html
import pdfplumber
from discover_sources import P,doc
from extract_master import base,grid,txt,ismenu,key

def document_rows(brands):
 by={r['brand']:r for r in brands};out=[]
 extras=json.loads((P/'metadata/extra_sources.json').read_text(encoding='utf-8'))
 tableseen=set();known={}
 for s in extras:
  if '/menu/detail?' not in s['url']:continue
  r=by[s['brand']];d=etree.fromstring((P/s['source_file']).read_bytes());info=d.find('.//commodityInfoDto')
  if info is None:continue
  al=info.findtext('allergyText') or '';name=info.findtext('cmdtNm') or '';desc=info.findtext('subExp') or '';marks=hashlib.sha256(al.encode()).hexdigest();sig=(r['brand'],marks)
  if al and sig not in tableseen:
   tableseen.add(sig);hd=doc(al.encode());date=re.search(r'(20\d\d)년\s*(\d{1,2})월\s*(\d{1,2})일',al);date='-'.join([date[1],date[2].zfill(2),date[3].zfill(2)]) if date else ''
   for ti,t in enumerate(hd.xpath('//table'),1):
    g=grid(t)
    for hi,h in enumerate(g[:5]):
     ni=next((i for i,v in enumerate(h) if key(v) in ['메뉴명','메뉴','제품명']),None)
     if ni is None:continue
     ai=next((i for i,v in enumerate(h) if re.search('직접|함유|알레르기|알러지',v) and i!=ni),None)
     ci=next((i for i,v in enumerate(h) if re.search('간접|교차',v) and i!=ni),None)
     if ai is None:continue
     for j,row in enumerate(g[hi+1:],hi+2):
      if len(row)<=max(ni,ai) or not ismenu(row[ni]) or key(row[ni]) in ['죽','반찬','비빔밥','메뉴명']:continue
      a=base(r,s,row[ni],row[ai],row[ci] if ci is not None and len(row)>ci else '',f'API allergyText table[{ti}]/tr[{j}]');a['source_reference_date']=date;out.append(a);known.setdefault((r['brand'],key(row[ni])),[]).append(a)
     break
  matches=known.get((r['brand'],key(name)),[])
  if matches:
   for a in matches:
    if desc:a['description_raw']=desc
  elif ismenu(name):
   a=base(r,s,name,locator='commodityInfoDto/cmdtNm');a['description_raw']=desc;a['notes']+=' Menu is in the current public catalog; allergen-table exact-name match was not established.';out.append(a)
  story=info.findtext('materialsStory') or ''
  if story:
   storytext=txt(doc(story.encode()))
   if storytext:
    for a in matches:
     a['ingredients_raw']=storytext;a['ingredient_scope']='official_ingredient_story_partial_not_full_recipe'
 for r in brands:
  for s in r['fetched_pages']:
   if s['mime']!='application/pdf' or not ('allergy.pdf' in s['url'] or 'Ingredient_Info.pdf' in s['url']):continue
   with pdfplumber.open(P/s['source_file']) as pdf:
    for pi,page in enumerate(pdf.pages,1):
     for ti,t in enumerate(page.extract_tables(),1):
      if r['brand']=='보배반점':
       for j,row in enumerate(t[1:],2):
        for ni,ai in [(0,1),(2,3)]:
         if len(row)<=ai or not row[ni] or not row[ai] or not ismenu(row[ni]):continue
         out.append(base(r,s,row[ni],row[ai],locator=f'PDF page {pi} table {ti} row {j} cols {ni+1}-{ai+1}'))
      if r['brand']=='샐러디':
       headers=['달걀','우유','메밀','땅콩','대두','밀','잣','호두','게','새우','오징어','고등어','조개류(굴, 전복, 홍합 포함)','복숭아','토마토','닭고기','돼지고기','소고기','아황산류(10mg/kg 이상 함유)'];group=''
       for j,row in enumerate(t[2:],3):
        if len(row)!=21 or not row[1] or not ismenu(row[1]):continue
        if row[0]:group=row[0].replace('\n',' ')
        marks=[(x or '').strip() for x in row[2:]]
        if any(v not in ['', '●'] for v in marks):continue
        a=base(r,s,row[1].replace('\n',' '),', '.join(h for h,v in zip(headers,marks) if v=='●'),locator=f'PDF page {pi} table {ti} row {j}')
        a['source_subcategory']=('샐러디 일반' if pi==1 else '샐러디&샌드위치 전용')+' / '+group;a['source_reference_date']='2026-10';a['allergen_status']='source_matrix_marked' if '●' in marks else 'source_matrix_unmarked';a['notes']+=' PDF rendering checked; 19 column positions verified. Blank cells are not an allergen-free claim. Page-specific shop/menu scope must be preserved.';out.append(a)
 ys=next(x for x in extras if x['brand']=='청년다방');r=by['청년다방']
 for i,row in enumerate(json.loads((P/'intermediate/youngdabang_transcription.json').read_text(encoding='utf-8')),1):
  al=row['allergens'];cross=''
  if ' / 복숭아' in al:al,cross=al.split(' / ',1)
  grouped='공통성분' in row['name'];a=base(r,ys,row['name'],'' if grouped else al,cross,locator=f'image {row["subcategory"]} row {i}',scope='components' if grouped else 'menu');a['source_subcategory']=row['subcategory'];a['verification_status']='manual_image_transcription_pending_second_review';a['notes']+=' Image inspected visually. Date in image filename is not treated as a confirmed update date.'
  if grouped:a['components_allergens_raw']=al;a['allergen_status']='component_declarations'
  out.append(a)
 fs=json.loads((P/'intermediate/finish_03.json').read_text(encoding='utf-8'));source=next(s for s in fs['fetched_pages'] if s['source_file'].endswith('8296b5fdd3d0b580.jpg'))
 for row in json.loads((P/'intermediate/frank_matrix.json').read_text(encoding='utf-8')):
  a=base(by['프랭크버거'],source,row['name'],row['allergens'],locator=f'image matrix {row["subcategory"]}; original y={row["y"]}; columns x=615+25*j')
  a['source_subcategory']=row['subcategory'];a['allergen_status']='source_matrix_marked' if row['allergens'] else 'source_matrix_unmarked';a['verification_status']='image_matrix_extracted_pending_second_review';a['notes']+=' Original image and enlarged crops inspected. Menu labels transcribed visually; 14 matrix columns read by black-dot detection. Blank cells are not allergen-free claims.'
  if row['name'] in ['프랭크버거','치즈버거','베이컨치즈버거','더블비프치즈버거','비프앤쉬림프버거','JG버거','깐쇼새우비프버거','맥앤치즈비프버거']:
   a['ingredients_raw']='소고기: 미국산, 호주산 섞음';a['ingredient_scope']='origin_label_partial_ingredient_not_full_recipe'
  elif row['name'] in ['100%한우갈릭버거','100%한우버거']:
   a['ingredients_raw']='소고기, 소고기(우지): 국내산(한우)';a['ingredient_scope']='origin_label_partial_ingredient_not_full_recipe'
  out.append(a)
 for row in json.loads((P/'intermediate/hongik_matrix.json').read_text(encoding='utf-8')):
  a=base(by['홍익돈까스'],row['source'],row['name'],row['allergens'],row['cross'],locator=f'image matrix row y={row["y"]}; 19 columns x=324+62.05*j',scope='menu_with_accompaniments')
  a['allergen_status']='source_matrix_marked' if row['allergens'] else 'source_matrix_unmarked';a['verification_status']='image_matrix_extracted_pending_second_review';a['notes']+=' Image inspected. O/X matrix preserved: '+json.dumps(row['matrix'],ensure_ascii=False)+'. Circled-number summaries and matrix cells may disagree; retain original evidence for review. Side dishes have separate declarations. Garnish/sauce notes on the original apply.';out.append(a)
 ms=json.loads((P/'metadata/mom_image_source.json').read_text(encoding='utf-8'))
 for row in json.loads((P/'intermediate/mom_matrix.json').read_text(encoding='utf-8')):
  a=base(by['맘스터치'],ms,row['name'],row['allergens'],locator=f'image {row["category"]} matrix row y={row["y"]}')
  a['source_reference_date']='2026-10-22';a['source_subcategory']=row['category'];a['allergen_status']='source_matrix_marked' if row['allergens'] else 'source_matrix_unmarked';a['verification_status']='image_matrix_extracted_pending_second_review';a['notes']+=' Official notice: https://momstouch.co.kr/brand/notice-view.php?idx=50 . Labels transcribed from small original; second review needed. Matrix cells: '+json.dumps(row['marks'],ensure_ascii=False);out.append(a)
 ims=json.loads((P/'metadata/image_sources.json').read_text(encoding='utf-8'));rolling=next(s for s in ims if s['brand']=='롤링파스타')
 for i,row in enumerate(json.loads((P/'intermediate/rolling_transcription.json').read_text(encoding='utf-8')),1):
  a=base(by['롤링파스타'],rolling,row['name'],row['allergens'],locator=f'image table data row[{i}]');a['verification_status']='manual_image_transcription_pending_second_review';a['notes']+=' Original top and bottom table crops inspected; text transcribed against the image. Image filename date is not treated as a verified update date.';out.append(a)
 return out
