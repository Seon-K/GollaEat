"""Brand-specific extraction with original declaration scope preserved."""
import json,re
from extract_master import base,txt,grid,ismenu,key

def structured(r,s,d):
 b=r['brand'];out=[]
 def make(name,al,loc,desc='',grouped=False):
  if not ismenu(name) or not al:return
  a=base(r,s,name,'' if grouped else al,locator=loc,scope='components' if grouped else 'menu')
  if grouped:a['components_allergens_raw']=al;a['allergen_status']='component_declarations'
  a['description_raw']=desc;out.append(a)
 if b=='자담치킨':
  for i,e in enumerate(d.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," info-chicken ")]'),1):
   names=e.xpath('.//h3');ps=e.xpath('./p');name=txt(names[0]) if names else '';al='';desc=[]
   for j,p in enumerate(ps):
    v=txt(p)
    if re.search('알레르기|알러지',v):
     al=re.sub(r'^.*?(?:표시\]|물질\s*[:：]|성분\s*[:：])','',v).strip()
     if not al or al==v:al=' '.join(txt(x) for x in ps[j+1:])
     break
    desc.append(v)
   make(name,al,f'div.info-chicken[{i}]',' '.join(desc),bool(re.search(r'[:：]',al)))
 if b=='60계치킨':
  for i,e in enumerate(d.xpath('//div[p[contains(@class,"stxt")]]'),1):
   ns=e.xpath('./p[contains(@class,"name")]');als=e.xpath('./p[contains(@class,"stxt")]');ds=e.xpath('./p[contains(@class,"text")]')
   if ns and als:
    al=re.sub(r'^.*?\]\s*','',txt(als[0])).strip(' •')
    make(txt(ns[0]),al,f'menu popup info[{i}]',txt(ds[0]) if ds else '',bool(re.search(r'[:：]',al)))
 if b=='빽다방':
  for i,e in enumerate(d.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," hover ")][h3]'),1):
   ns=e.xpath('./h3');ps=e.xpath('.//p[contains(@class,"menu_ingredient_basis")]')
   als=[re.sub(r'^.*?[:：]\s*','',txt(x)) for x in ps if '알레르기' in txt(x)]
   if ns and als:make(txt(ns[0]),' / '.join(dict.fromkeys(als)),f'div.hover[{i}]',' '.join(txt(x) for x in e.xpath('./p[@class="txt"]')))
 if b=='피자마루' and '/information/03' in s['url']:
  for ti,t in enumerate(d.xpath('//table'),1):
   g=grid(t)
   if not g or len(g[0])<10 or not any('우유'==key(x) for x in g[0]):continue
   for j,row in enumerate(g[1:],2):
    if len(row)!=len(g[0]) or not ismenu(row[1]):continue
    als=[g[0][i] for i,v in enumerate(row) if i>=2 and v in ('O','○','●','o')]
    a=base(r,s,row[1],', '.join(als),locator=f'table[{ti}]/tr[{j}]');a['source_subcategory']=row[0];a['allergen_status']='source_matrix_marked';a['notes']+=' Original marks: '+json.dumps(dict(zip(g[0][2:],row[2:])),ensure_ascii=False)+'. Blank matrix cells are not converted to an allergen-free claim.';out.append(a)
 if b=='설빙' and 'menu_view.php' in s['url']:
  ns=d.xpath('//div[@class="productTitle"]')
  # Actual page name is the first Korean paragraph in the menu detail heading.
  if not ns:ns=d.xpath('//div[@class="menu_info"]//h2|//div[@class="menu_tit"]|//div[@class="menu_view"]//h2')
  for e in d.xpath('//div[@class="title" and contains(text(),"알레르기")]'):
   sib=e.getnext()
   if ns and sib is not None:make(txt(ns[0]),txt(sib),'allergen title sibling')
 if b=='명랑핫도그' and '/pop/menu-popup' in s['url']:
  ns=d.xpath('//h3[contains(@class,"popup-menu-title")]')
  for e in d.xpath('//h4[contains(.,"알레르기")]'):
   sib=e.getnext()
   if ns and sib is not None:make(txt(ns[0]),txt(sib),'h4 allergen following p',' '.join(txt(x) for x in d.xpath('//p[contains(@class,"popup-menu-dec")]')))
 if b=='파리바게뜨' and '/product/' in s['url']:
  ns=d.xpath('//h1[contains(@class,"product")]|//h1[contains(@class,"entry-title")]|//h2[contains(@class,"product-title")]')
  for e in d.xpath('//*[not(self::script or self::style) and (contains(text(),"알레르기") or contains(text(),"알러지"))]'):
   if e.tag in ['a','title','button']:continue
   v=txt(e);al=''
   if re.search(r'[:：]',v):al=re.split(r'[:：]',v,maxsplit=1)[1].strip()
   elif e.getnext() is not None:al=txt(e.getnext())
   if ns and al and len(al)<500:make(txt(ns[0]),al,'product allergen label')
 if b=='공차' and '/product_detail?' in s['url']:
  ns=d.xpath('//p[contains(concat(" ",@class," ")," t1 ")]');als=d.xpath('//p[contains(@class,"caution") and contains(.,"알레르기")]')
  if ns:
   if als:make(txt(ns[0]),' / '.join(re.sub(r'^.*?[:：]\s*','',txt(e)) for e in als),'p.caution allergen declaration',' '.join(txt(e) for e in d.xpath('//p[contains(concat(" ",@class," ")," t2 ")]')))
   else:out.append(base(r,s,txt(ns[0]),locator='product title; declaration absent'))
 if b=='가마치통닭':
  ns=d.xpath('//h3[@id="bo_b_title"]')
  for e in d.xpath('//th[contains(.,"알레르기")]'):
   sib=e.getnext()
   if ns and sib is not None:make(txt(ns[0]),txt(sib),'allergen th following td')
 if b=='컴포즈커피' and 'dispCafemenuGalleryItem' in s['url']:
  ns=d.xpath('//h1[@id="detailTitle"]');ps=d.xpath('//p[@id="allergenIngredients"]')
  if ns and ps:make(txt(ns[0]),re.sub(r'^알레르기 성분\s*[:：]\s*','',txt(ps[0])),'#allergenIngredients')
 if b=='포케올데이' and '/allergy' in s['url']:
  for si,e in enumerate(d.xpath('//script'),1):
   code=e.text or ''
   if 'allergyListing(' not in code or 'function allergyListing' in code:continue
   group=re.search(r'allergy_sort_item_wrap\.wrap(\d+)',code);group=group[1] if group else ''
   pattern=r'''name\s*:\s*(['"])(.*?)\1\s*,\s*value\s*:\s*(['"])(.*?)\3'''
   for j,m in enumerate(re.finditer(pattern,code,re.S),1):
    name=re.sub(r'<br\s*/?>',' ',m[2],flags=re.I);a=base(r,s,name,m[4],locator=f'inline script[{si}] name/value pair[{j}]',scope='component' if group in ['1','2','3','4','5'] else 'menu')
    a['source_subcategory']='official allergy group wrap'+group;a['notes']+=' Source groups base, main protein, sauce and extra toppings separately. Component declarations are not automatically combined into a full order.';out.append(a)
 if b=='던킨' and '/menu/view?' in s['url']:
  ns=d.xpath('//h4')
  for e in d.xpath('//*[not(self::script or self::style) and normalize-space(text())="알레르기 정보"]'):
   sib=e.getnext()
   if len(ns)==1 and sib is not None:make(txt(ns[0]),txt(sib),'menu allergen label following sibling')
 # Menu-only records are explicit unknowns, not inferred declarations.
 selectors={
  '푸라닭':('//p[@class="title"]','/menu/view.asp'),
  '와플대학':('//p[@class="product_name"]','/menu/'),
  '김가네':('//p[@class="menu_name"]','board=menu_01'),
  '역전우동':('//h2','/menu/'),
  '빽보이피자':('//div[@class="name"]','theborn_brand'),
  '청년피자':('//div[@class="info_title"]/p','menu_detail_'),
 }
 if b in selectors:
  xp,urlpart=selectors[b]
  if urlpart in s['url']:
   for i,e in enumerate(d.xpath(xp),1):
    name=txt(e)
    if ismenu(name):out.append(base(r,s,name,locator=f'official menu name {xp}[{i}]'))
 if b=='이삭토스트' and 'ptype=view' in s['url']:
  ns=[e for e in d.xpath('//h3') if txt(e) and txt(e)!='메뉴']
  if len(ns)==1:out.append(base(r,s,txt(ns[0]),locator='menu detail h3'))
 return out
