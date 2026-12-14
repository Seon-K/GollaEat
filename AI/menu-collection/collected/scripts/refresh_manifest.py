"""Recover complete source provenance from saved response cache, even between checkpoints."""
import hashlib,json,re
from discover_sources import P
rs=json.loads((P/'metadata/source_discovery.json').read_text(encoding='utf-8'));by={r['selection_number']:r for r in rs}
sp=P/'intermediate/supplemental_discovery.json'
if sp.exists():
 for r in json.loads(sp.read_text(encoding='utf-8')):
  old=by[r['selection_number']];old['fetched_pages']+=r['fetched_pages'];old['fetch_errors']+=r['fetch_errors']
paths={}
for p in (P/'sources').iterdir():
 m=re.match(r'^(\d{2})_([a-f0-9]{16})\.',p.name)
 if m:paths.setdefault(m[2],[]).append((int(m[1]),p))
for p in (P/'intermediate/discovery_cache').glob('*.json'):
 try:
  meta=json.loads(p.read_text(encoding='utf-8'));raw=p.with_suffix('.bin');sha=hashlib.sha256(raw.read_bytes()).hexdigest()
  for n,source in paths.get(sha[:16],[]):
   if n not in by:continue
   r=by[n];u=meta['final_url']
   if not any(s['url']==u and s['source_file']==str(source.relative_to(P)).replace('\\','/') for s in r['fetched_pages']):r['fetched_pages'].append({'url':u,'source_file':str(source.relative_to(P)).replace('\\','/'),'mime':meta['mime'],'sha256':sha,'retrieved_at':meta['retrieved_at']})
 except (OSError,ValueError,KeyError):pass
(P/'metadata/merged_manifest.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2),encoding='utf-8')
print('brands',len(rs),'sources',sum(len(r['fetched_pages']) for r in rs),flush=True)
