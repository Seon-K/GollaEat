"""Retry public roots previously stopped only by missing robots responses."""
import concurrent.futures,json
from discover_sources import P
import continue_collection as cc
rs=json.loads((P/'metadata/source_discovery.json').read_text(encoding='utf-8'))
names=['후라이드참잘하는집','투썸플레이스','신전떡볶이','배떡','오구쌀피자']
cc.EXTRA.update({r['brand']:[r['official_url']] for r in rs if r['brand'] in names})
out=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 for r in ex.map(cc.run,[r for r in rs if r['brand'] in names]):
  out.append(r);(P/'intermediate/supplemental_discovery.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
