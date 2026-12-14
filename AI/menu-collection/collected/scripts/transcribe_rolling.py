import json
from pathlib import Path
P=Path(__file__).resolve().parent.parent;H=dict(zip('EMSTCBWPURQLAN',['계란','우유','대두','토마토','닭고기','쇠고기','밀','돼지고기','굴','새우','오징어','조개류','아황산류','호두']))
text='''알리오 올리오|EMSTCBW
봉골레 파스타|EMWPL
매운 우삼겹 오일 파스타|EMSTCBW
씨푸드 오일 파스타|EMSCBWRQL
까르보나라|EMSCBWPU
매운 크림 파스타|EMSCBW
로제 크림 쉬림프 파스타|EMSTCBWR
스테이크 크림 파스타|EMSTCBWP
해물 크림 파스타|EMSCBWRQL
토마토 파스타|EMSTCW
토마토 미트 파스타|EMASTBW
매운 우삼겹 토마토 파스타|EMSTCBW
치즈 듬뿍 오븐 파스타|EMASTBW
해물 토마토 파스타|EMSTCWRQL
뻬쉐 파스타|EMSTCWRPQLU
버터 갈릭 파스타|EMSCBW
청양 불고기 파스타|EMSCBWPU
불고기 크림 파스타|EMSCBWPU
고르곤졸라 피자(S/M)|EMSCWP
마르게리따 피자(S/M)|EMSTCW
롤링 함박 스테이크|EMSTCBWPU
찹 스테이크|MSTCBWPU
시그니처 포크 스테이크|EMASCBTWP
우삼겹 도리아|EMSCBWP
베이컨 김치 도리아|MSCBWRPQLU
불고기 필라프|EMSCBWRPQLU
스테이크 필라프|EMSCBWPU
우삼겹 필라프 / 쉬림프 필라프|EMSCBWRPQLU
베이컨 크림 리조또|EMSCBWP
쉬림프 토마토 리조또|EMSTCBWRPQLU
그린 샐러드|EMASTW
리코타 치즈 샐러드|EMASTNW
머쉬룸 스프 / 콘 스프|MSCBWP
티라미수|EMSCBWP
올리브 브레드|EMAW
갈릭스틱|SW
복숭아에이드|복숭아
자몽에이드|S
블루레몬에이드|A
레몬망고에이드|A
체리베리에이드|A
체리와인에이드|A
아이스큐브망고치즈|EM
피치레몬 아이스티|대두, 복숭아
글라스 와인|A
소시지 토핑|SCBWP
계란후라이 토핑|E
함박스테이크 토핑|EMSBWP
눈꽃 치즈 토핑|M
롤링 경양식 돈까스|EMSTCBWPU
프렌치프라이(감자튀김)|S
베이컨 치즈 프라이|MSP
꿀고구마 프라이|S
치즈 오븐 라자냐|EMASTCBWP
오븐 머쉬룸크림뇨끼|EMSCBWP
반숙 오믈렛 토핑|EMSC
감자치즈 포카치아|MSW
수비드 포크 스테이크|EMSTCBWP
수비드 치킨 스테이크|EMSCBWP
통감자 치즈 그라탕|EMSCWP
고구마 치즈 그라탕|EMSCWP
단호박 치즈 그라탕|EMSCWP
쉬림프 바질 크림 파스타|EMSCWRU
롤링 오믈렛 브런치|EMASTCBWP'''
out=[]
for line in text.splitlines():
 n,code=line.split('|');al=', '.join(H[x] for x in code) if all(x in H for x in code) else code
 out.append({'name':n,'allergens':al})
(P/'intermediate/rolling_transcription.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('ROWS',len(out))
