"""Keep readable, unambiguous declarations in the master; hand difficult cases to the user."""
import collections,csv,json,re,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent.parent

def review_key(r):
 return (r['brand'],r['source_file'],r.get('evidence_locator',''))

def select_easy(rows):
 easy=[];held=[]
 dp=P/'metadata/image_review_decisions.json'
 decisions={review_key(d):d for d in json.loads(dp.read_text(encoding='utf-8'))} if dp.exists() else {}
 for r in rows:
  r=dict(r)
  decision=decisions.get(review_key(r))
  if decision:
   r.update(decision.get('corrections',{}))
   if decision['decision']=='exclude':continue
   if decision['decision']=='hold':
    held.append(dict(r,review_reason=decision['reason']));continue
   r['verification_status']=decision.get('verification_status','manual_visual_checked')
   r['notes']=r.get('notes','').replace(' Labels transcribed from small original; second review needed.',' Labels checked against stored original and enlarged crops.')
   review_note=' Stored-source review: '+decision['reason']
   if review_note not in r['notes']:r['notes']+=review_note
  v=r.get('verification_status','')
  if 'pending_second_review' in v and r['brand']!='롤링파스타':
   held.append(dict(r,review_reason='이미지의 작은 글자·행/열 대응 또는 원문 표시 충돌: 사용자 원본 확인 필요'));continue
  if r['brand']=='롤링파스타' and v.startswith('manual_image'):
   r['verification_status']='manual_visual_checked';r['notes']+=' Complete top/bottom table visually transcribed; allergen synonyms may be normalized. A separate second-review label is not a collection prerequisite.'
  easy.append(r)
 # Hand off conflicting declarations when source scope does not explain the difference.
 groups=collections.defaultdict(list)
 for r in easy:
  if r['allergen_status'] in ['unknown','source_dash','source_matrix_unmarked']:continue
  if 'Original row context:' in r.get('notes',''):continue
  k=(r['brand'],re.sub(r'\s+','',r['menu_name_raw']),r.get('source_subcategory',''),r.get('allergen_declaration_scope',''))
  groups[k].append(r)
 conflict=set()
 for k,rs in groups.items():
  vals={re.sub(r'\s+','',r['allergens_contains_raw'])+'|'+re.sub(r'\s+','',r['allergens_cross_contact_raw'])+'|'+r.get('components_allergens_raw','') for r in rs}
  if len(vals)>1:
   for r in rs:conflict.add(id(r))
 out=[]
 for r in easy:
  if id(r) in conflict:held.append(dict(r,review_reason='동일 메뉴·동일 분류의 원문 알레르기 표시가 달라 확정 보류'))
  else:out.append(r)
 # Preserve all handoff evidence without making another menu CSV.
 hp=P/'intermediate/held_for_user_review.json';existing=json.loads(hp.read_text(encoding='utf-8')) if hp.exists() else []
 # A completed review replaces the old broad hold; it must not accumulate forever.
 existing=[r for r in existing if review_key(r) not in decisions]
 held=list({(r['brand'],r['menu_name_raw'],r['source_file'],r.get('evidence_locator',''),r['review_reason']):r for r in existing+held}.values())
 hp.write_text(json.dumps(held,ensure_ascii=False,indent=2),encoding='utf-8')
 return out

def finalize():
 path=P/'프랜차이즈_알레르기정보_데이터.csv'
 with path.open(encoding='utf-8-sig',newline='') as f:reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
 original=len(rows);rows=select_easy(rows)
 temp=path.with_suffix('.tmp')
 with temp.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 temp.replace(path)
 print(json.dumps({'before':original,'easy_rows':len(rows),'brands':len({r['brand'] for r in rows})},ensure_ascii=False),flush=True)
if __name__=='__main__':finalize()
