import json
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parent.parent;s=json.loads((P/'metadata/mom_image_source.json').read_text(encoding='utf-8'));a=np.asarray(Image.open(P/s['source_file']).convert('L'));H='알류|우유|메밀|땅콩|대두|밀|고등어|게|새우|돼지고기|복숭아|토마토|아황산류|호두|닭고기|쇠고기|오징어|조개류|잣'.split('|')
chicken=['후덕죽 XO사천 빅싸이순살','후덕죽 XO사천 빅싸이순살맥스']
for prefix in ['간장마늘','갓쏘킹','맘스양념','매직풍 치킨','셰프스 버번','핫치즈','핫치즈밤','후덕죽 치킨','후라이드']:
 chicken += [prefix+' '+v for v in ['빅싸이순살','빅싸이순살맥스','와우순살','와우순살맥스']]
 if prefix!='갓쏘킹':chicken.append(prefix if prefix.endswith(('치킨','후라이드')) else prefix+'치킨')
chicken += ['반반치킨(후라이드+간장마늘)','반반치킨(후라이드+맘스양념)','치파오떡강정','케이준떡강정','간장마늘떡강정','후라이드통다리','닭강정트리오']
burger='후덕죽 쿵파오싸이버거|후덕죽 XO통모짜새우버거|후덕죽 XO쉬림프싸이플렉스버거|내슈빌핫치킨버거|후덕죽 싸이버거|후덕죽 통새우버거|아라비아따치즈버거|딥치즈싸이버거|화이트갈릭싸이버거|쉬림프싸이플렉스버거|싸이플렉스버거|싸이버거|불싸이버거|휠렛버거|딥치즈버거|언빌리버블버거|화이트갈릭버거|새우불고기버거|불고기버거|더블불고기버거|통새우버거|그릴드버거|그릴드베이컨버거|스모키스매쉬버거|더블스매쉬버거|스매쉬버거|그릴드불고기버거|햄치즈휠렛버거|베이컨치폴레싸이버거'.split('|')
pizza='꽉트로미트피자|불고기 대파크림치즈엣지|콤비네이션 갈릭포테이토엣지|페퍼로니 슈레드햄엣지|매직풍 피자|바삭옥수수통새우피자|BBQ플래터피자|싸이피자|치즈피자|트리플미트피자(싱글피자)|불고기페퍼로니피자(싱글피자)|더블치즈포테이토피자(싱글피자)'.split('|')
side='플래티스 빅쏘스|트리플스 빅쏘스|스윗스 빅쏘스|빠삭 어니언링|허이궈쵸코볼|솔티카라멜볼|당근볼|(음료, 소스 별도) 트리플 스낵업|(음료, 소스 별도) 치즈 스낵업|치킨치즈스틱|미트칠리감자|바삭크림치즈볼|케이준양념감자|치즈감자|매콤김떡만|갈릭김떡만|치즈스틱|오리지널팝콘볼|고구마치즈팝콘볼|할라피뇨너겟|콘치즈그라탕|갈릭디핑소스(소포장)|핫소스(소포장)|치즈오븐파스타|국물떡볶이|핫윙|치즈가루(소포장)|콘샐러드(소포장)|코울슬로(소포장)|버번소스(소포장)|딥스모크소스(소포장)|고마카레 시즈닝(소포장)|매콤치즈마요소스(소포장)|양념소스(소포장)|랜치소스(소포장)|케찹(소포장)|허니머스타드(소포장)'.split('|')
# Low-resolution labels are kept as manual candidates pending a second source check.
sections=[('치킨',chicken,198,795,201,672),('버거',burger,832,1151,152,667),('피자',pizza,1189,1355,157,672),('사이드',side,1393,1782,146,669),('음료','밀크스파클|핫식스스파클|핫식스얼사펀스파클|메론스파클|스크류베리스파클'.split('|'),1821,1876,146,669),('토핑',['치즈토핑'],1915,1927,157,672)]
out=[]
for cat,names,y1,y2,left,right in sections:
 ys=np.where((a[y1:y2+1,left+2:right-2]<240).sum(axis=1)>(right-left-4)*.8)[0]+y1
 bounds=sorted(set([y1,y2]+ys.tolist()));bounds=[v for i,v in enumerate(bounds) if i==0 or v-bounds[i-1]>2]
 assert len(bounds)-1==len(names),(cat,len(names),bounds)
 xs=np.where((a[y1:y2,:]<245).sum(axis=0)>(y2-y1)*.82)[0];cols=[int(x) for x in xs if left<=x<right]+[right];assert len(cols)==20,(cat,cols)
 for i,name in enumerate(names):
  y=round((bounds[i]+bounds[i+1])/2);marks=[]
  for x1,x2 in zip(cols,cols[1:]):
   x=round((x1+x2)/2);marks.append(int((a[y-2:y+3,x-2:x+3]<180).sum())>2)
  out.append({'name':name,'allergens':', '.join(h for h,m in zip(H,marks) if m),'category':cat,'y':y,'marks':dict(zip(H,marks))})
 print(cat,len(names),[(r['name'],r['allergens']) for r in out[-len(names):]][:1])
(P/'intermediate/mom_matrix.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('ROWS',len(out))
