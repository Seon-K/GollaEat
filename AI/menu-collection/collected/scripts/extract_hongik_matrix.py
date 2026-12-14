import json
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parent.parent;jobs=json.loads((P/'intermediate/ocr_jobs.json').read_text(encoding='utf-8'))
N={8:'홍익돈까스 / 런치까스 / 경양식세트B|특등심까스 / 안심까스|더블치즈돈까스|함박돈까스|생선까스 정식|돈까스 정식 / 경양식세트C|세트A / 경양식세트A|세트B',9:'모둠까스|고구마치즈롤까스|치즈롤까스|카레등심 / 안심|치즈까스|스노우철판돈까스|로제돈까스|스파이시어니언돈까스',10:'해물볶음우동|베이컨볶음우동|볶음짬뽕|홍익우동 / 소우동|냉모밀 / 소냉모밀|판모밀',11:'까르보나라 / 스파이시까르보나라|토마토치즈파스타|해물크림파스타|해물토마토파스타|알리오올리오|로제파스타|머쉬룸크림파스타|카레크림파스타',12:'새우볶음밥|불고기볶음밥|돈까스필라프|홍익도시락1호|홍익도시락2호|홍익도시락3호',13:'바삭콘크랩|크랩샌드|씨푸드사이드콤보|사이드콤보|쉬림프볼|순살치킨|카레추가|스노우치즈샐러드',14:'깍두기|단무지|피클|양배추샐러드|크림스프|밥(깨고명)|국물'}
H='알류|우유|메밀|땅콩|호두|대두|밀|잣|복숭아|토마토|아황산류|돼지고기|닭고기|소고기|고등어|게|새우|오징어|조개류'.split('|');out=[]
for idx,names in N.items():
 s=next(j['source'] for j in jobs if Path(j['input']).name==f'ocr_{idx}_0.png');a=np.asarray(Image.open(P/s['source_file']).convert('RGB'));mask=(a[:,:,0]>130)&(a[:,:,1]<95)&(a[:,:,2]<90);counts=mask[:,300:1475].sum(axis=1);ys=np.where(counts>8)[0];groups=[]
 for y in ys:
  if not groups or y>groups[-1][-1]+1:groups.append([int(y)])
  else:groups[-1].append(int(y))
 centers=[(g[0]+g[-1])/2 for g in groups if 20<=len(g)<=45 and g[0]>210];names=names.split('|');assert len(names)==len(centers),(idx,len(names),centers)
 for n,y in zip(names,centers):
  marks=[]
  for j,h in enumerate(H):
   x=round(324+62.05*j);cy=round(y);cell=mask[cy-18:cy+19,x-18:x+19];center=mask[cy-2:cy+3,x-2:x+3];assert cell.sum()>20,(idx,n,h);marks.append('X' if center.sum()>2 else 'O')
  out.append({'name':n,'source':s,'allergens':', '.join(h for h,m in zip(H,marks) if m=='O'),'matrix':dict(zip(H,marks)),'y':y,'cross':'우동면과 메밀면은 같은 시설에서 조리되고 있어 메밀 성분이 포함될 수 있습니다.' if idx==10 else '일부 원재료는 알레르기 유발 식품을 취급하는 시설에서 제조될 수 있습니다.'})
 print(idx,[(r['name'],r['allergens']) for r in out[-len(names):]][:2])
(P/'intermediate/hongik_matrix.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('ROWS',len(out))
