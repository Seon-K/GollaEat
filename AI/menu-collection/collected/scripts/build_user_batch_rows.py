"""Normalize this user-supplied batch without inferring menu-wide allergens."""
import collections,hashlib,json,re
from lxml import html
from discover_sources import P,NOW,doc
from extract_master import base,grid,txt
def read(n):return json.loads((P/n).read_text(encoding='utf-8'))
brands={r['brand']:r for r in read('metadata/merged_manifest.json')}
def meta(path,url=''):
 raw=(P/path).read_bytes();return {'url':url,'source_file':path,'sha256':hashlib.sha256(raw).hexdigest(),'retrieved_at':NOW}
sources=read('metadata/user_batch_sources.json');follow=read('intermediate/user_batch_followups.json');catalogs=read('intermediate/user_batch_catalogs.json');attachments=read('metadata/user_attachment_sources.json')
out=[];diagnostics=[]
def add(brand,s,name,allergens='',cat='',loc='',scope='menu',verification='source_structure_checked'):
 a=base(brands[brand],s,name.strip(),allergens,locator=loc,scope=scope);a['source_subcategory']=cat;a['verification_status']=verification
 out.append(a);return a
manual_raw=(P/'intermediate/user_batch_manual.txt').read_bytes();sha=hashlib.sha256(manual_raw).hexdigest();path='sources/user_tables_'+sha[:16]+'.txt';(P/path).write_bytes(manual_raw);user_source=meta(path)
for line_number,line in enumerate(manual_raw.decode('utf-8').splitlines(),1):
 if not line or line.startswith('#'):continue
 if line.startswith('@'):
  brand,cat,origin=line[1:].split('|');brand={'굽네치킨':'굽네'}.get(brand,brand);continue
 name,al=line.split('|',1)
 s=user_source if origin=='user_table' else next(x for x in follow if x['brand']=='배떡' and x.get('source_file')) if origin=='baedduck' else attachments[int(origin)-1]
 names=name.split('·') if brand=='배떡' else ['후라이드','닭다리','닭날개','윙봉'] if brand=='네네치킨' and name=='후라이드,닭다리,닭날개,윙봉' else [name]
 for nm in names:
  a=add(brand,s,nm,al,cat,f'user supplied table line {line_number}' if origin=='user_table' else f'attachment {origin}; transcribed table line {line_number}',verification='user_transcription_not_independently_verified' if origin=='user_table' else 'supplied_image_visual_checked')
  if origin=='user_table':
   a['notes']+=' Authority: user-provided transcription; official page/popup has not been independently checked for this record.'
   a['allergen_status']='user_supplied_declaration' if al else 'source_matrix_unmarked'
  elif not al:a['allergen_status']='source_blank'
  if brand=='동대문엽기떡볶이':
   a['allergen_status']='user_supplied_unverified';a['verification_status']='official_source_unverified';a['allergen_declaration_scope']='menu_group_summary_unverified';a['notes']+=' Attachment is a summary screenshot without official source identity. Reference only; do not treat as verified official menu declaration.'
  if brand=='배떡':a['notes']+=' Official image linked from https://baedduck.com/AllergyInformation . Grouped menu labels explicitly share one declaration; split only the listed names.'
  if '옥수수' in al:a['notes']+=' Corn wording preserved as supplied. Do not automatically classify corn as one of the standardized statutory allergen categories.'
  if '유전자변형' in al:a['notes']+=' GMO-corn possibility is a separate source annotation, not a cross-contact declaration or proof that corn is a standardized allergen.'
# The FAQ explicitly qualifies both its ingredients and completeness.
a=add('신전떡볶이',attachments[1],'떡볶이 양념','대두, 밀, 토마토, 우유, 조개류','FAQ 일부 공개 성분','attachment 2 FAQ answer',scope='component_partial',verification='supplied_image_visual_checked')
a['allergen_status']='partial_declaration';a['ingredients_raw']='동물성 성분의 원재료(ex 다시다 고기분말류 등)가 들어가긴 하나 소량인 부분';a['ingredient_scope']='faq_examples_partial_not_full_recipe';a['notes']+=' FAQ uses 등 and states precise ingredients/quantities are not disclosed. Not a complete menu-by-menu allergen list. Other sides are only described broadly as containing fish/meat; do not assign specific allergens to every side.'
for row in read('intermediate/user_image_matrices.json'):
 a=add(row['brand'],row['source'],row['name'],row['allergens'],row['category'],f'attachment {1 if row["brand"]=="노브랜드버거" else 15}; image matrix original row y={row["y"]}',verification='supplied_image_matrix_checked')
 a['allergen_status']='source_matrix_marked' if row['allergens'] else 'source_matrix_unmarked';a['notes']+=' Original-resolution user image inspected. Header columns and row alignment checked. Blank cells are not an allergen-free claim. Matrix: '+json.dumps(row['matrix'],ensure_ascii=False)
 if row['other']:a['allergens_contains_raw']+='; 기타 표시: '+row['other']
 if row['brand']=='푸라닭':a['notes']+=' Source version VER.261021A. Shared-manufacturing-facility information is stated to be omitted; no cross-contact absence inferred.'
# Direct HTML table: delivery product scope and shared utensils stay explicit.
s=next(s for s in sources if s['brand']=='롯데리아');d=doc((P/s['source_file']).read_bytes())
cross=next((txt(e) for e in d.xpath('//p|//li') if '같은 조리기구' in txt(e)), '')
category=''
for i,tr in enumerate(d.xpath('//table[1]//tr')[1:],2):
 cells=tr.xpath('./th|./td')
 # The original HTML has stale rowspans (e.g. 35 spanning only 29 products).
 # Explicit section labels reset the category; first product cells then align
 # directly, regardless of the malformed visual rowspan expansion.
 if cells and cells[0].get('rowspan'):category=txt(cells[0]);cells=cells[1:]
 row=[txt(c) for c in cells]
 if len(row)<2 or not row[0] or row[0]=='제품명':continue
 a=add('롯데리아',s,row[0],row[1],category,f'table[1]/tr[{i}]; explicit section cell, unexpanded product cells');a['source_reference_date']='2026-10-19';a['allergens_cross_contact_raw']=cross
 if not row[1]:a['allergen_status']='source_blank'
 if len(row)>3 and row[-1]:a['ingredients_raw']=row[-1];a['ingredient_scope']='origin_label_partial_ingredient_not_full_recipe'
 a['notes']+=' Official delivery nutrition sheet; stale category rowspans corrected using explicit section cells, without shifting product/allergen cells. Set/combo declarations apply to the source-listed configuration; do not reuse as a standalone burger declaration.'
# BBQ serves CP949 without a reliable charset declaration. Decode explicitly.
s=next(s for s in sources if s['brand']=='BBQ');d=html.fromstring((P/s['source_file']).read_bytes().decode('cp949'));bbq_official=set()
for ti,t in enumerate(d.xpath('//table'),1):
 g=grid(t)
 if not g or not any('알러지' in c or '알레르' in c for c in g[0]):continue
 for i,row in enumerate(g[1:],2):
  if len(row)<3 or not row[1]:continue
  a=add('BBQ',s,row[1],row[2],row[0],f'table[{ti}]/tr[{i}]');bbq_official.add(re.sub(r'\s+','',row[1]))
  if not row[2]:a['allergen_status']='source_blank'
  a['notes']+=' CP949 decoded explicitly from saved bytes; Unicode text checked.'
# Public API called by the official nutrition UI.
for s in follow:
 if s['brand']!='피자나라치킨공주' or not s.get('source_file'):continue
 for i,r in enumerate(json.loads((P/s['source_file']).read_bytes())):
  if r.get('delete'):continue
  a=add(s['brand'],s,r['menuName'],r.get('allergy','').strip(),r.get('menuCategoryType',''),f'public menu-nutrition API uuid={r["uuid"]}')
  a['topping_info_raw']=r.get('topping','').strip();a['ingredients_raw']=r.get('countryOrigin','').strip();a['ingredient_scope']='origin_label_partial_ingredient_not_full_recipe' if a['ingredients_raw'] not in ['','-'] else 'not_collected'
  a['notes']+=' Official UI endpoint. API creation time is not used as the source update date.'
for s in catalogs:
 if not s.get('source_file'):continue
 if s['brand']=='페리카나' and '/allergie' in s['url']:
  for gi,group in enumerate(json.loads((P/s['source_file']).read_bytes())['result_data']):
   for i,r in enumerate(group['cateList']):
    a=add('페리카나',s,r['menuNm'],r.get('menuAllergie',''),group['cateNm'],f'API result_data[{gi}].cateList[{i}]');a['ingredients_raw']=r.get('originNm','');a['ingredient_scope']='origin_label_partial_ingredient_not_full_recipe' if a['ingredients_raw'] else 'not_collected';a['notes']+=' Landing page displays reference date 2023-09-27; actual API content update date is not confirmed.'
 if s['brand']=='뚜레쥬르' and '/detail.asp?' in s['url']:
  d=doc((P/s['source_file']).read_bytes());names=d.xpath('//span[@class="name"]');labels=d.xpath('//th[contains(.,"알레르기 정보")]')
  if not names:diagnostics.append({'brand':s['brand'],'url':s['url'],'error':'menu title missing'});continue
  al=txt(labels[0].getnext()) if labels and labels[0].getnext() is not None else ''
  a=add('뚜레쥬르',s,txt(names[0]),al,'빵 (사용자 지정 ref=2 전체 목록)','span.name and allergen information th following td');desc=d.xpath('//div[@class="p_desc2"]');a['description_raw']=txt(desc[0]) if desc else '';a['notes']+=' Scope: all products reached from the supplied bread list ref=2, including its pagination. Other product categories were not part of this list.'
for s in read('intermediate/user_bhc_details.json'):
 if not s.get('source_file'):diagnostics.append(s);continue
 data=json.loads((P/s['source_file']).read_bytes());r=data.get('body')
 if not isinstance(r,dict):diagnostics.append({'brand':'bhc','url':s['url'],'error':'body missing'});continue
 comps=[x for x in r.get('allergenInfo',[]) if x.get('allergen')]
 a=add('bhc',s,r['productNm'],'','공식 상품 상세',f'API productCd={r["productCd"]}; allergenInfo',scope='components',verification='source_structure_checked')
 a['components_allergens_raw']=json.dumps(comps,ensure_ascii=False);a['allergen_status']='component_declarations' if comps else 'unknown';a['description_raw']=r.get('description','');a['notes']+=' Each ingredient/component line in the popup is preserved separately. Bone-in, boneless batter and sauces may be displayed together; no union is asserted for every option.'
# Use the visible official web-tool result when direct TLS negotiation failed.
webpath='sources/user_web_norang.json';text=read(webpath);s=meta(webpath,'https://www.norangtongdak.co.kr/about/');cat=''
for m in re.finditer(r'^L(\d+): (.*)$',text,re.M):
 line=int(m[1]);v=m[2]
 if not 16<=line<=71:continue
 parts=[x.strip() for x in v.split('|')]
 if len(parts)==3:cat,name,al=parts
 elif len(parts)==2:name,al=parts
 else:continue
 a=add('노랑통닭',s,name,al,cat,f'official web result line {line}');a['allergens_cross_contact_raw']='모든 제품은 동일한 조리 환경에서 만들어지므로 알레르기 유발 성분이 비의도적으로 혼입될 수 있습니다.'
 if not al:a['allergen_status']='source_blank'
# User authorized these third-party pages. Keep their authority and indirect flags.
H={'egg':'난류','milk':'우유','buckwheat':'메밀','peanut':'땅콩','soybean':'대두','wheat':'밀','mackerel':'고등어','crab':'게','shrimp':'새우','pork':'돼지고기','peach':'복숭아','tomato':'토마토','sulfites':'아황산류','walnut':'호두','chicken':'닭고기','beef':'쇠고기','squid':'오징어','shellfish':'조개류','pineNut':'잣'}
for s in sources+catalogs:
 if s['brand'] not in ['꾸브라꼬숯불치킨','BBQ'] or 'alddak.kr' not in s['url'] or not s.get('source_file'):continue
 d=doc((P/s['source_file']).read_bytes());parts=[]
 for sc in d.xpath('//script/text()'):
  for m in re.finditer(r'self\.__next_f\.push\((\[.*?\])\)',sc,re.S):
   try:
    v=json.loads(m[1]);parts.append(v[1] if len(v)>1 and isinstance(v[1],str) else '')
   except ValueError:pass
 joined=''.join(parts).replace('\\"','"');idx=joined.find('"categories":')
 if idx<0:diagnostics.append({'brand':s['brand'],'url':s['url'],'error':'third party categories missing'});continue
 cats,_=json.JSONDecoder().raw_decode(joined[idx+13:])
 for group in cats:
  for r in group['products']:
   if s['brand']=='BBQ' and re.sub(r'\s+','',r['name']) in bbq_official:continue
   al=r.get('allergens',{});other=r.get('otherAllergenLabels',{})
   direct=[H.get(k,k) for k in al.get('contains',[])]+other.get('contains',[]);indirect=[H.get(k,k) for k in al.get('attention',[])]+other.get('attention',[])
   a=add(s['brand'],s,r['name'],', '.join(direct),group['name'],f'third-party productId={r["productId"]}',verification='third_party_source_extracted');a['allergens_cross_contact_raw']=', '.join(indirect);a['allergen_status']='third_party_declaration' if direct else 'unknown';a['notes']+=' Authority: user-authorized third-party alddak; not an independently obtained official declaration. Source route: '+r.get('sourceRoute','')+'. Attention/indirect flags preserved separately.'
# Persist the exact supplement so build_master can reproduce the new main CSV.
(P/'intermediate/user_batch_rows.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'intermediate/user_batch_extraction_diagnostics.json').write_text(json.dumps(diagnostics,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'rows':len(out),'by_brand':dict(collections.Counter(r['brand'] for r in out)),'diagnostics':len(diagnostics)},ensure_ascii=False),flush=True)
