"""Append user-specified third-party pages and the visually checked matrix."""
import collections,hashlib,json,re
from pathlib import Path
from PIL import Image
from discover_sources import P,NOW,doc
from extract_master import base

def read(n):return json.loads((P/n).read_text(encoding='utf-8'))
def save(n,v):(P/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
brands={r['brand']:r for r in read('metadata/merged_manifest.json')};out=[]
raw=Path('C:/Users/human/AppData/Local/Temp/codex-clipboard-e8262f31-864f-408b-a6f6-0055500b45b8.png').read_bytes();sha=hashlib.sha256(raw).hexdigest();path=f'sources/user_batch4_attachment_1_{sha[:16]}.png';(P/path).write_bytes(raw)
s={'attachment_number':1,'brand':'고봉민김밥','url':'','source_file':path,'sha256':sha,'mime':'image/png','retrieved_at':NOW,'origin':'user_attachment','pixel_size':Image.open(P/path).size};save('intermediate/user_attachment_sources_batch4.json',[s])
for fn in ['intermediate/user_batch4_matrix.txt','intermediate/user_batch4_matrix_checked.json']:
 raw=(P/fn).read_bytes();digest=hashlib.sha256(raw).hexdigest();(P/f'sources/{Path(fn).stem}_{digest[:16]}{Path(fn).suffix}').write_bytes(raw)
headers=['알류(가금류)','우유','메밀','땅콩','대두','밀','고등어','게','새우','돼지고기','복숭아','토마토','아황산류','호두','닭고기','쇠고기','오징어','조개류(굴,전복,홍합 포함)','잣']
for r in read('intermediate/user_batch4_matrix_checked.json'):
 assert r['expected']==r['observed'] and all(v==0 or v>=45 for v in r['scores'])
 al=', '.join(headers[i-1] for i in r['expected']);a=base(brands['고봉민김밥'],s,r['name'],al,locator=f'batch4 attachment 1; original image row center y={r["y"]}; section={r["category"]}')
 a['source_subcategory']=r['category'];a['verification_status']='supplied_image_matrix_checked';a['allergen_status']='source_matrix_marked' if al else 'source_matrix_unmarked'
 a['notes']+=' Original-resolution source matrix visually transcribed; 63 rows x 19 allergen columns independently checked for circle presence using pixels. Blank cells are not a verified absence claim. Source legend 알류(가금류) preserved as written. Matrix column numbers: '+','.join(map(str,r['expected']))+'. Source footnote: 본사 제품 사용 기준의 알레르기 정보이며 사입 제품을 사용하시는 경우 해당 자료를 활용할 수 없습니다. Exact official source URL/reference date not provided.'
 if '토핑' in r['category']:a['allergen_declaration_scope']='component';a['notes']+=' Topping-only declaration; not automatically merged into the parent menu.'
 out.append(a)
H={'egg':'난류','milk':'우유','buckwheat':'메밀','peanut':'땅콩','soybean':'대두','wheat':'밀','mackerel':'고등어','crab':'게','shrimp':'새우','pork':'돼지고기','peach':'복숭아','tomato':'토마토','sulfites':'아황산류','walnut':'호두','chicken':'닭고기','beef':'쇠고기','squid':'오징어','shellfish':'조개류','pineNut':'잣'}
diagnostics=[];sources=read('metadata/user_batch4_sources.json')
for s in sources:
 s['brand']={'이디야커피':'이디야'}.get(s['brand'],s['brand']);assert not s.get('error'),s
 d=doc((P/s['source_file']).read_bytes());parts=[]
 for sc in d.xpath('//script/text()'):
  for m in re.finditer(r'self\.__next_f\.push\((\[.*?\])\)',sc,re.S):
   try:
    v=json.loads(m[1]);parts.append(v[1] if len(v)>1 and isinstance(v[1],str) else '')
   except ValueError:pass
 joined=''.join(parts).replace('\\"','"');idx=joined.find('"categories":');assert idx>=0
 cats,_=json.JSONDecoder().raw_decode(joined[idx+13:]);date=re.search(r'마지막 확인일\s*(\d{4}-\d{2}-\d{2})',s.get('text',''));assert date
 seen=set();statuses=collections.Counter();cat_counts={}
 for group in cats:
  cat_counts[group['name']]=len(group['products'])
  for r in group['products']:
   al=r.get('allergens',{});other=r.get('otherAllergenLabels',{});direct=[H.get(k,k) for k in al.get('contains',[])]+other.get('contains',[]);indirect=[H.get(k,k) for k in al.get('attention',[])]+other.get('attention',[])
   key=(r['name'],group['name'],tuple(direct),tuple(indirect))
   if key in seen:continue
   seen.add(key);a=base(brands[s['brand']],s,r['name'],', '.join(direct),locator=f'batch4 third-party category={group["name"]}; productId={r["productId"]}')
   a['source_subcategory']=group['name'];a['verification_status']='third_party_source_extracted';a['allergens_cross_contact_raw']=', '.join(indirect);a['allergen_status']='third_party_declaration' if direct else 'unknown';a['source_reference_date']=date[1]
   a['notes']+=' User-specified third-party alddak, not independently obtained official menu declarations. Source route: '+r.get('sourceRoute','')+'. Reported last checked date belongs to alddak, not a confirmed official update date. Source allergyStatus: '+str(r.get('allergyStatus',''))+'. Attention flags preserved separately in cross-contact field as third-party caution flags; no specific cross-contact mechanism inferred. Empty lists are not allergen-free claims. Original HOT/ICED/EX/caffeine/name context retained.'
   out.append(a);statuses[str(r.get('allergyStatus',''))]+=1
 diagnostics.append({'brand':s['brand'],'source_reference_date':date[1],'category_counts':cat_counts,'status_counts':dict(statuses)})
save('metadata/user_batch4_sources.json',sources);save('intermediate/user_batch4_rows.json',out);save('intermediate/user_batch4_extraction_diagnostics.json',diagnostics)
save('intermediate/user_batch4_missing.json',[{'brand':'김가네','reason':'User message has the brand label followed by an empty field; no source URL, table, or image supplied for this brand. Existing rows unchanged.','requested_information':'김가네 메뉴별 알레르기 표 이미지·파일 또는 링크'}])
print(json.dumps({'rows':len(out),'by_brand':dict(collections.Counter(r['brand'] for r in out)),'diagnostics':diagnostics},ensure_ascii=False),flush=True)
