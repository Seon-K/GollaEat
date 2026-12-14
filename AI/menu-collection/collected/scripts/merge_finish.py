import json
from discover_sources import P
rs=json.loads((P/'metadata/merged_manifest.json').read_text(encoding='utf-8'));updates={r['brand']:r for r in json.loads((P/'intermediate/finish_discovery.json').read_text(encoding='utf-8'))}
rs=[updates.get(r['brand'],r) for r in rs]
(P/'metadata/merged_manifest.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2),encoding='utf-8')
print(sum(len(r['fetched_pages']) for r in rs))
