import json,concurrent.futures
from discover_sources import P
import continue_collection as cc
cc.EXTRA={
'맘스터치':['https://momstouch.co.kr/home.php'],
'디저트39':['https://dessert39.com/main.php'],
'컴포즈커피':['https://composecoffee.com/index1'],
'꾸브라꼬숯불치킨':['https://kkubeurakko.com/index'],
'스쿨푸드':['http://www.schoolfood.co.kr/main/main.html'],
'요아정':['https://www.yoajung.co.kr/bbs/content.php?co_id=main2']}
rs=json.loads((P/'metadata/merged_manifest.json').read_text(encoding='utf-8'));out=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 for r in ex.map(cc.run,[r for r in rs if r['brand'] in cc.EXTRA]):
  out.append(r);(P/'intermediate/landing_discovery.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
