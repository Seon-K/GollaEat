"""Preserve user tables, explicit scope decisions and user-selected third-party data."""
import collections,hashlib,json,re
from discover_sources import P,NOW,doc
from extract_master import base

def read(n):return json.loads((P/n).read_text(encoding='utf-8'))
def save(n,v):(P/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
brands={r['brand']:r for r in read('metadata/merged_manifest.json')};out=[]
raw=(P/'intermediate/user_batch5_manual.txt').read_bytes();sha=hashlib.sha256(raw).hexdigest();path=f'sources/user_batch5_transcription_{sha[:16]}.txt';(P/path).write_bytes(raw)
s={'url':'','source_file':path,'sha256':sha,'retrieved_at':NOW,'origin':'user_transcription'};save('metadata/user_batch5_transcription_source.json',[s])
for lineno,line in enumerate(raw.decode('utf-8').splitlines(),1):
 if not line or line.startswith('#'):continue
 if line.startswith('@'):brand,cat=line[1:].split('|');continue
 cells=line.split('|');group,al=cells[:2];linkid=cells[2] if len(cells)>2 else ''
 for name in group.split(' & '):
  a=base(brands[brand],s,name,'' if al=='[정보 미표시]' else al.lstrip("'"),locator=f'batch5 user text line {lineno}; original label={group}')
  a['source_subcategory']=cat;a['verification_status']='user_transcription_not_independently_verified';a['allergen_status']='unknown' if al=='[정보 미표시]' else 'user_supplied_declaration'
  a['notes']+=' User-provided table transcription; not independently verified against official allergen labels. Original row context: '+group+'. Source spelling retained; no ingredient-name inference or statutory allergen mapping.'
  if group!=name:a['notes']+=' Explicit joint declaration split between the two named menus; allergens unchanged.'
  if al.startswith("'"):a['notes']+=' Original leading apostrophe in allergen text was retained in the archived transcription; removed as a punctuation artifact in the allergen field.'
  if brand=='김가네':
   a['notes']+=' User repeated the heading 스쿨푸드, but gimgane.co.kr links and the preceding missing 김가네 table identify this as 김가네; interpreted brand correction recorded explicitly.'
   if linkid:a['source_url']='https://gimgane.co.kr/board/index.php?board=menu_01&idx='+linkid+'&sca=3';a['notes']+=' URL is supplied as a reference; saved source bytes are the user transcription, not the official popup. The fetched category page does not expose the allergen popup text.'
   if al=='[정보 미표시]':a['notes']+=' User reports no allergen information button in the detail screen. This is not a declaration of allergen absence.'
  if name in ['육감고기 추가','돈까스(토핑용)','마리드레싱']:a['allergen_declaration_scope']='component'
  out.append(a)
H={'egg':'난류','milk':'우유','buckwheat':'메밀','peanut':'땅콩','soybean':'대두','wheat':'밀','mackerel':'고등어','crab':'게','shrimp':'새우','pork':'돼지고기','peach':'복숭아','tomato':'토마토','sulfites':'아황산류','walnut':'호두','chicken':'닭고기','beef':'쇠고기','squid':'오징어','shellfish':'조개류','pineNut':'잣'}
diagnostics=[];sources=read('metadata/user_batch5_sources.json')
for s in sources:
 if s['brand']!='마왕족발':continue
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
   seen.add(key);a=base(brands[s['brand']],s,r['name'],', '.join(direct),locator=f'batch5 third-party category={group["name"]}; productId={r["productId"]}')
   a['source_subcategory']=group['name'];a['verification_status']='third_party_source_extracted';a['allergens_cross_contact_raw']=', '.join(indirect);a['allergen_status']='third_party_declaration' if direct else 'unknown';a['source_reference_date']=date[1]
   a['notes']+=' User-specified third-party alddak, not independently obtained official menu declarations. Source route: '+r.get('sourceRoute','')+'. Reported last checked date belongs to alddak, not a confirmed official update date. Source allergyStatus: '+str(r.get('allergyStatus',''))+'. Attention flags preserved separately in cross-contact field as third-party caution flags; no specific cross-contact mechanism inferred. Empty lists are not allergen-free claims. Original HOT/ICED/EX/caffeine/name context retained.'
   out.append(a);statuses[str(r.get('allergyStatus',''))]+=1
 diagnostics.append({'brand':s['brand'],'source_reference_date':date[1],'category_counts':cat_counts,'status_counts':dict(statuses)})

save('intermediate/user_batch5_rows.json',out);save('intermediate/user_batch5_extraction_diagnostics.json',diagnostics)
print(json.dumps({'rows':len(out),'by_brand':dict(collections.Counter(r['brand'] for r in out)),'diagnostics':diagnostics},ensure_ascii=False),flush=True)
