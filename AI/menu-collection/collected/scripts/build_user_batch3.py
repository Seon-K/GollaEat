"""Archive batch 3 images; preserve source declarations without allergen inference."""
import collections,hashlib,json,re
from pathlib import Path
from PIL import Image
from discover_sources import P,NOW,doc
from extract_master import base

def read(n):return json.loads((P/n).read_text(encoding='utf-8'))
def save(n,v):(P/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
names='846a02f7-7b9e-4c24-b463-7e39d0d2b03e 718e10d5-2fc4-4cc8-b745-5947e4afa9f2 7f43c82d-47c8-4f1f-b1c4-58abdac06709 0ac59fd9-fa44-41cd-845c-4881112518fa a863ad3b-6712-4890-be9d-b5bbf1b9f78b ae26ece6-af83-448c-b5b9-c55e010c4ef4 d9b79279-c8ae-4185-9f2d-1af0bd3be596 01b199dd-a17e-4682-90aa-9a01b012b85a ec0263ff-5ed1-4fcf-9d8a-caf2d8456b84 bb3ba707-526b-45f7-829d-a1460256df6d 5802a6e2-56a8-4127-a48d-5ed7519ea601'.split()
sources=[]
for i,n in enumerate(names,1):
 raw=(Path('C:/Users/human/AppData/Local/Temp')/('codex-clipboard-'+n+'.png')).read_bytes();sha=hashlib.sha256(raw).hexdigest();path=f'sources/user_batch3_attachment_{i}_{sha[:16]}.png';(P/path).write_bytes(raw)
 sources.append({'attachment_number':i,'url':'','source_file':path,'sha256':sha,'mime':'image/png','retrieved_at':NOW,'origin':'user_attachment','pixel_size':Image.open(P/path).size})
save('intermediate/user_attachment_sources_batch3.json',sources)
raw=(P/'intermediate/user_batch3_manual.txt').read_bytes();sha=hashlib.sha256(raw).hexdigest();(P/f'sources/user_batch3_transcription_{sha[:16]}.txt').write_bytes(raw)
brands={r['brand']:r for r in read('metadata/merged_manifest.json')};out=[];default=None
for lineno,line in enumerate(raw.decode('utf-8').splitlines(),1):
 if not line or line.startswith('#'):continue
 if line.startswith('@'):brand,category,origin=line[1:].split('|');default=None;continue
 if line.startswith('='):default=line[1:];continue
 cells=line.split('|');name=cells[0];al=cells[1] if len(cells)>1 else default;extra=cells[2] if len(cells)>2 else '';assert al is not None,(lineno,line)
 s=sources[int(origin)-1];a=base(brands[brand],s,name,'' if al=='[주의문구]' else al,locator=f'batch3 attachment {origin}; section {category}; transcription line {lineno}')
 a['source_subcategory']=category;a['verification_status']='supplied_image_visual_checked'
 a['notes']+=' Batch3 user attachment, original-resolution visually checked. User states most source images are official-homepage material; exact original URL is not supplied, so individual official provenance is not independently confirmed. Source dash/blank does not establish absence of allergens.'
 if extra:a['notes']+=' Source annotation: '+extra
 if al=='[주의문구]':a['allergen_status']='unknown';a['description_raw']=extra;a['notes']+=' The cell contains an infant consumption warning, not a food-allergen declaration.'
 if brand=='서오릉피자':
  a['source_reference_date']='2026-06';a['notes']+=' Shared declarations across L/R retained once; nutrition/weight values are outside this collection.'
  if category!='피자 메뉴' and category!='사이드 메뉴':a['allergen_declaration_scope']='component'
 if brand=='요아정':a['notes']+=' Source notice: 각 지점마다 성분에 조금씩 차이가 있을 수 있습니다. The header list of 22 substances is a legend, not a menu-wide declaration. Overlapping screenshot rows transcribed once.'
 if brand=='요거트월드':a['allergen_declaration_scope']='component';a['notes']+=' Supplied tables cover topping ingredients and fruit, not the complete yogurt menu. No allergens inferred from ingredient names.'
 if brand=='와플대학':
  a['source_reference_date']='2026-10-15';a['notes']+=' 표준 레시피 기준. 옵션 선택에 따른 알레르기는 상단 선택 항목을 확인. Selected cream/gelato/toppings are independent component rows; no automatic union.'
  if category in ['선택 크림','선택 젤라또 아이스크림','토핑 & 과자']:a['allergen_declaration_scope']='component'
  if name in ['벌집꿀','꿀떡젤라또컵(젤라또)']:a['notes']+=' Source warning: 벌집꿀은 만 12개월 미만 영아의 섭취를 삼가주시기 바랍니다.'
  if '계피' in al or '헤이즐넛' in al:a['notes']+=' Additional named source substances preserved verbatim, without statutory-category mapping.'
 if brand=='메가MGC커피':
  a['allergen_declaration_scope']='menu_variant';a['notes']+=' Standard-recipe sheet; order options can change values. HOT/ICE, decaffeinated, 기존/변경 and seasonal scopes retained. Last column is 대체당 함유 정보, not cross-contact information; recorded only as a source annotation. Sheet has no explicit overall reference date; season labels are not used as update dates.'
 out.append(a)

# Parse only JSON data from the user-specified third-party page; never execute scripts.
H={'egg':'난류','milk':'우유','buckwheat':'메밀','peanut':'땅콩','soybean':'대두','wheat':'밀','mackerel':'고등어','crab':'게','shrimp':'새우','pork':'돼지고기','peach':'복숭아','tomato':'토마토','sulfites':'아황산류','walnut':'호두','chicken':'닭고기','beef':'쇠고기','squid':'오징어','shellfish':'조개류','pineNut':'잣'}
s=next(s for s in read('metadata/user_batch3_sources.json') if s['brand']=='디저트39');d=doc((P/s['source_file']).read_bytes());parts=[]
for sc in d.xpath('//script/text()'):
 for m in re.finditer(r'self\.__next_f\.push\((\[.*?\])\)',sc,re.S):
  try:
   v=json.loads(m[1]);parts.append(v[1] if len(v)>1 and isinstance(v[1],str) else '')
  except ValueError:pass
joined=''.join(parts).replace('\\"','"');idx=joined.find('"categories":');assert idx>=0
cats,_=json.JSONDecoder().raw_decode(joined[idx+13:]);seen=set();statuses=collections.Counter()
for group in cats:
 for r in group['products']:
  al=r.get('allergens',{});other=r.get('otherAllergenLabels',{});direct=[H.get(k,k) for k in al.get('contains',[])]+other.get('contains',[]);indirect=[H.get(k,k) for k in al.get('attention',[])]+other.get('attention',[])
  # Category repetitions are retained as explicit source context, then exact identities deduplicated.
  key=(r['name'],group['name'],tuple(direct),tuple(indirect))
  if key in seen:continue
  seen.add(key);a=base(brands['디저트39'],s,r['name'],', '.join(direct),locator=f'third-party category={group["name"]}; productId={r["productId"]}')
  a['source_subcategory']=group['name'];a['verification_status']='third_party_source_extracted';a['allergens_cross_contact_raw']=', '.join(indirect);a['allergen_status']='third_party_declaration' if direct else 'unknown';a['source_reference_date']='2026-06-04'
  a['notes']+=' User-specified third-party alddak page, not an independently obtained official declaration. Last checked date 2026-06-04 is reported by alddak. Source route: '+r.get('sourceRoute','')+'. Source allergyStatus: '+str(r.get('allergyStatus',''))+'. Attention flags are preserved separately in cross-contact field as third-party caution flags; exact physical cross-contact mechanism is not inferred. Empty lists are not an allergen-free claim.'
  out.append(a);statuses[str(r.get('allergyStatus',''))]+=1
save('intermediate/user_batch3_rows.json',out)
save('intermediate/user_batch3_extraction_diagnostics.json',{'dessert_status_counts':dict(statuses),'manual_rows':len(out)-sum(statuses.values()),'by_brand':dict(collections.Counter(r['brand'] for r in out))})
print(json.dumps({'rows':len(out),'by_brand':dict(collections.Counter(r['brand'] for r in out)),'dessert_status_counts':dict(statuses)},ensure_ascii=False),flush=True)
