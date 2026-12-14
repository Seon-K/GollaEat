"""Persist the review of saved image evidence and restore clear rows reproducibly."""
import collections,csv,hashlib,json,re,shutil
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parent.parent

def read(name):return json.loads((P/name).read_text(encoding='utf-8'))
def save(name,value):(P/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')

def matrix_check():
 """Independent check over whole cell interiors, rather than center pixels."""
 a=np.array(Image.open(P/'sources/02_92eb4f9d648b5769.png').convert('L'))
 sections=[('치킨',198,795,201,672),('버거',832,1151,152,667),('피자',1189,1355,157,672),('사이드',1393,1782,146,669),('음료',1821,1876,146,669),('토핑',1915,1927,157,672)]
 differences=[]
 for cat,y1,y2,left,right in sections:
  xs=np.where((a[y1:y2,:]<245).sum(axis=0)>(y2-y1)*.82)[0]
  cols=[int(x) for x in xs if left<=x<right]+[right]
  assert len(cols)==20
  for row in read('intermediate/mom_matrix.json'):
   if row['category']!=cat:continue
   y=row['y']
   for (h,mark),x1,x2 in zip(row['marks'].items(),cols,cols[1:]):
    count=int((a[y-3:y+4,x1+3:x2-2]<150).sum())
    if mark!=(count>4):differences.append((row['name'],h,mark,count))
 return differences

if __name__=='__main__':
 hp=P/'intermediate/held_for_user_review.json';backup=P/'backups/held_before_stored_source_review.json'
 if not backup.exists():shutil.copy2(hp,backup)
 held=read('backups/held_before_stored_source_review.json')
 assert len(held)==284
 diffs=matrix_check()
 print('MOM independent matrix check discrepancies:',diffs,flush=True)
 assert not diffs,'Inspect the corresponding original cells before proceeding'
 # These six labels cannot be resolved confidently from the saved 700px image.
 mom_unclear={'플래티스 빅쏘스','트리플스 빅쏘스','스윗스 빅쏘스','허이궈쵸코볼','핫식스얼사펀스파클','메론스파클'}
 young_names={'통통숯살치킨':'통통순살치킨','허니진장순살치킨':'허니간장순살치킨','엔젤치즈볼':'엔젤치즈'}
 decisions=[]
 for row in held:
  brand=row['brand'];name=row['menu_name_raw'];corrections={};decision='include'
  reason='저장 원본 및 확대본에서 메뉴명과 해당 행의 알레르기 표시를 대조함. 빈 표시는 알레르기 없음으로 해석하지 않음.'
  if brand=='맘스터치':
   if name in mom_unclear:
    decision='hold';reason='700px 저장 원본을 확대해도 메뉴명의 일부 글자를 확정하기 어려움. 알레르기 표의 해당 행 위치는 확보했으며, 정확한 메뉴명만 더 선명한 공식 표에서 확인 필요. 후보 이름은 미확정 전사임.'
   if name.startswith('갓쏘킹'):
    corrections['menu_name_raw']=name.replace('갓쏘킹','갓빠삭',1)
    reason+=' 치킨명은 원본 글자 및 저장 공식 메뉴 HTML의 갓빠삭치킨 표기와 대조하여 갓빠삭으로 수정.'
  elif brand=='청년다방':
   if name in young_names:corrections['menu_name_raw']=young_names[name]
   reason+=' 4개 영역의 55개 항목을 확인. 돈가스 공통성분은 구성품 범위로 유지하고 혼입 가능성 문구는 별도 보존.'
  elif brand=='프랭크버거':
   reason+=' 버거 15행·사이드/음료 26행과 알레르기 14열의 검은 점 표시를 대조함.'
  elif brand=='홍익돈까스':
   if name=='더블치즈돈까스':
    decision='hold';reason='원본 메뉴명 아래 요약에 ⑲(조개류)가 있으나 같은 행 O/X 표의 조개류는 X임. 조개류 표시가 원문 내부에서 충돌하여 확정 보류.'
   elif name=='순살치킨':
    decision='hold';reason='원본 메뉴명 아래 요약에 ①(알류)가 있으나 같은 행 O/X 표의 알류는 X임. 알류 표시가 원문 내부에서 충돌하여 확정 보류.'
   elif name=='홍익도시락1호':
    # Original X was misclassified by the old center-pixel detector.
    corrections['allergens_contains_raw']=', '.join(h.strip() for h in row['allergens_contains_raw'].split(',') if h.strip()!='잣')
    corrections['notes']=row['notes'].replace('"잣": "O"','"잣": "X"')
    reason+=' 잣 칸은 원본 X와 번호 요약에서 모두 미표시이므로 기존 픽셀 추출 오독을 수정.'
   if decision=='include':reason+=' 7개 원본 표의 O/X 및 메뉴 아래 번호 요약을 대조함. 로제파스타 소고기는 양쪽 모두 표시되어 충돌 없음. 밥 고명·소스 등 함께 제공되는 범위는 원문대로 유지.'
  else:raise AssertionError(brand)
  decisions.append({'brand':brand,'source_file':row['source_file'],'evidence_locator':row['evidence_locator'],'original_menu_name':name,'decision':decision,'reason':reason,'corrections':corrections})
 save('metadata/image_review_decisions.json',decisions)
 with (P/'프랜차이즈_알레르기정보_데이터.csv').open(encoding='utf-8-sig',newline='') as f:
  reader=csv.DictReader(f);fields=reader.fieldnames;current=list(reader)
 from finalize_easy_collection import select_easy
 # Re-review is reproducible: replace this evidence's previous master rows.
 keys={(r['brand'],r['source_file'],r['evidence_locator']) for r in held}
 current=[r for r in current if (r['brand'],r['source_file'],r['evidence_locator']) not in keys]
 output=select_easy(current+held)
 for r in output:
  r.pop('review_reason',None)
  r['menu_id']=hashlib.sha256(json.dumps([r['brand'],r['menu_name_raw'],r['source_sha256'],r['evidence_locator']],ensure_ascii=False).encode()).hexdigest()[:20]
 assert len({r['menu_id'] for r in output})==len(output)
 output.sort(key=lambda r:(r['brand'],r['menu_name_raw']))
 temp=(P/'프랜차이즈_알레르기정보_데이터.csv').with_suffix('.tmp')
 with temp.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(output)
 temp.replace(P/'프랜차이즈_알레르기정보_데이터.csv')
 approved=collections.Counter(d['brand'] for d in decisions if d['decision']=='include')
 print(json.dumps({'approved':dict(approved),'restored':sum(approved.values()),'master_rows':len(output),'remaining_held':len(read('intermediate/held_for_user_review.json'))},ensure_ascii=False),flush=True)
