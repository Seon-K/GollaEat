import json,numpy as np
from PIL import Image
from discover_sources import P
sources=json.loads((P/'metadata/user_attachment_sources.json').read_text(encoding='utf-8'))
def centers(ys,gap=1):
 groups=[]
 for y in ys:
  if not groups or y>groups[-1][-1]+gap:groups.append([int(y)])
  else:groups[-1].append(int(y))
 return [(g[0]+g[-1])/2 for g in groups]
out=[]
s=sources[0];a=np.asarray(Image.open(P/s['source_file']).convert('RGB'));ys=centers(np.where((a[1485:3065,65:160].mean(2)<110).sum(1)>2)[0]+1485)
ys=[y for y in ys if min(abs(y-v) for v in [1494,2120,2196,2446.5,2872,2994.5,3000.5])>3]
groups={
'버거':'어메이징 더블업|시그니처|오리지널|미트 마니아|그릴드 불고기|갈릭앤갈릭|메가바이트|크런치 치킨|트리플 베이컨|치폴레 치킨|오리지널 새우|더블 그릴드 불고기|치즈|통새우 갑스|그릴드 불고기 라이트|모짜 치폴레 베이컨|에그 치즈 불고기|아보카도 타코|스모크 바비큐|버크셔K 카츠|버크셔K 카츠 어니언|데일리 치킨|NBB 훅|NBB 펀치',
'에그 모닝':'베이컨 포테이토 에그 모닝|머쉬룸 치즈 에그 모닝',
'버거(토핑)':'에그프라이|아메리칸치즈|베이컨|패티|해쉬브라운|할라피뇨|모짜치즈패티|참깨 번|브리오슈 번',
'사이드':'크리스피 상하이 포크 S,L|허브 순살 치킨 M,L|감자튀김 M,L|어니언 링|크리스피 너겟 3,5조각|크런치 새우볼|크런치 윙 2,4조각|인절미 치즈볼|슈가버터 프라이|치즈스틱|쉐킷 프라이|레몬 크림 새우|와플 치킨|메이플 고구마|슈크림 츄러스|아이스 슈',
'샐러드':'치킨 시저 샐러드|그린 샐러드|풀드포크 샐러드|아보카도 새우 샐러드',
'음료수':'핫초코|칠성사이다제로'}
names=[(c,n) for c,ns in groups.items() for n in ns.split('|')];assert len(names)==len(ys),(len(names),len(ys),ys)
H='대두|밀|우유|토마토|쇠고기|난류|조개류|돼지고기|닭고기|아황산류|새우|오징어|게'.split('|');xs=[190,237,283,341,408,467,526,598,670,743,809,868,920]
oyster={'메가바이트','크런치 치킨','트리플 베이컨','통새우 갑스','스모크 바비큐','NBB 훅','풀드포크 샐러드'}
for (cat,name),y in zip(names,ys):
 cy=round(y);marks=[int((a[cy-6:cy+7,x-6:x+7].mean(2)<140).sum())>8 for x in xs]
 al=[('조개류(굴)' if h=='조개류' and name in oyster else h) for h,m in zip(H,marks) if m]
 out.append({'brand':'노브랜드버거','name':name,'category':cat,'allergens':', '.join(al),'y':y,'source':s,'matrix':dict(zip(H,marks)),'other':''})
s=sources[14];a=np.asarray(Image.open(P/s['source_file']).convert('RGB')).astype(int)
ys=centers(np.where((a[260:1922,100:395].max(2)<140).sum(1)>4)[0]+260,gap=3)
names='씬 후라이드 (뼈/순(다리)살/윙콤보/쿼터레그)|홍고추마요 (뼈/순(다리)살/윙콤보)|마요피뇨 (뼈/순(다리)살/윙콤보)|치즈인이유 (뼈/순(다리)살/윙콤보)|블랙알리오 (뼈/순(다리)살/윙콤보)|콘소메이징 (뼈/순(다리)살/윙콤보)|고추마요치킨 (뼈/순(다리)살/윙콤보)|나폴리 투움바 (뼈/순(다리)살/윙콤보)|일품깐풍 (뼈/순(다리)살/윙콤보)|마불로악마 (뼈/순(다리)살/윙콤보/쿼터레그)|마마치 (뼈/순(다리)살/윙콤보/쿼터레그)|파불로치킨 (뼈/순(다리)살/윙콤보)|달콤양념치킨 (뼈/순(다리)살/윙콤보)|블랙마불로 (뼈/순(다리)살/윙콤보)|블랙마요 (뼈/순(다리)살/윙콤보)|블랙투움바 (뼈/순(다리)살/윙콤보)|크런치 콘 치즈|크리스피 까쓰오 감자전|에그인헬|베이컨 치즈 프라이|나쵸 타코 플래터|감바스 알리오|블랙치즈볼|크림치즈볼|베이컨 감자볼|3색볼|타코볼|후라잉 진미채|레귤러컷|꼬친새우|모듬감자|일품 어묵탕|후라잉 닭발|매콤 국물닭발|땡큐베리황도|고추마요 먹태&믹스넛|블랙치즈스틱|기름떡볶이 (달콤)|기름떡볶이 (블랙)|기름떡볶이 (레드)|기름떡볶이 (투움바)|기름떡볶이 (깐풍)|유미네 떡볶이 (오리지널)|매콤 국물떡볶이|골뱅이무침쫄면|날치알주먹밥|맥케인 보틀넥 프라이|베이컨 (토핑)|체다치즈소스|코울슬로|코울슬로 (포장)|고추마요소스 (보틀/소포장)|악마소스 (소포장)|달콤양념소스 (소포장)|홍고추마요소스 (소포장)|어니언렌치소스 (소포장)|케찹|냉동절단옥수수|즉석밥|치자치킨무'.split('|')
assert len(names)==len(ys),(len(names),len(ys))
H='닭고기|알류|우유|땅콩|호두|대두|밀|새우|돼지고기|쇠고기|토마토|메밀|복숭아|아황산류|고등어|게|오징어|조개류|잣'.split('|')
gold=(a[:,:,0]>a[:,:,1]+15)&(a[:,:,1]>a[:,:,2]+20)&(a[:,:,0]>140)&(a[:,:,1]<210)
others={2:'캐슈넛, 바질',3:'코코넛',8:'참깨',11:'사과, 참깨',35:'코코넛, 아몬드',41:'참깨',49:'사과',50:'사과',55:'사과, 바질'}
for i,(name,y) in enumerate(zip(names,ys)):
 cy=round(y);marks=[int(gold[cy-9:cy+10,round(426+48*j)-8:round(426+48*j)+9].sum())>20 for j in range(19)]
 al=', '.join(h for h,m in zip(H,marks) if m)
 out.append({'brand':'푸라닭','name':name,'category':'치킨' if i<16 else '사이드·소스·기타','allergens':al,'y':y,'source':s,'matrix':dict(zip(H,marks)),'other':others.get(i,'')})
(P/'intermediate/user_image_matrices.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('ROWS',len(out),flush=True)
for r in out:
 if r['name'] in ['어메이징 더블업','그린 샐러드','미트 마니아','씬 후라이드 (뼈/순(다리)살/윙콤보/쿼터레그)','기름떡볶이 (깐풍)','케찹']:print(r['name'],r['allergens'],r['other'],flush=True)
