import json
from pathlib import Path
from PIL import Image
import numpy as np
headers=['난류','우유','땅콩','대두','밀','게','새우','돼지고기','토마토','아황산류','닭고기','쇠고기','오징어','조개류']
burgers='프랭크버거|치즈버거|베이컨치즈버거|쉬림프버거|비프앤쉬림프버거|JG버거|더블비프치즈버거|K불고기버거|K핫불고기버거|청양마요쉬림프버거|100%한우갈릭버거|100%한우버거|파닭파닭 치킨버거|깐쇼새우비프버거|맥앤치즈비프버거'.split('|')
sides='순살치킨 후라이드(기본)|순살치킨 청양마요|순살치킨 양념|바삭어니언링|해쉬포테이토(1개)|오징어링(3개)|프렌치프라이|치즈프렌치프라이|치즈스틱(3개)|더치즈볼(3개)|치킨텐더(2개)|통가슴살후라이드(1개)|버팔로윙봉(2+2)|자이언트통닭다리(1개)|콘샐러드|코울슬로|콜라(매장용)|제로콜라(매장용)|사이다(매장용)|탐스오렌지제로(매장용)|아메리카노|아이스아메리카노|바닐라밀크쉐이크|토마토케찹(소포장)|허니머스타드(소포장)|치킨용소스(소포장)'.split('|')
a=np.asarray(Image.open(Path(__file__).resolve().parent.parent / 'sources/03_8296b5fdd3d0b580.jpg').convert('L'));out=[]
for cat,names,y0 in [('버거',burgers,1754.5),('사이드&음료',sides,2138.5)]:
 for i,n in enumerate(names):
  y=round(y0+23.1*i);marks=[]
  for j,h in enumerate(headers):
   x=615+25*j;patch=a[y-5:y+6,x-4:x+5];marks.append(int((patch<90).sum())>8)
  out.append({'name':n,'allergens':', '.join(h for h,m in zip(headers,marks) if m),'subcategory':cat,'y':y,'marks':marks})
(Path(__file__).resolve().parent.parent / 'intermediate/frank_matrix.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(len(out));print([(r['name'],r['allergens']) for r in out[-4:]])
