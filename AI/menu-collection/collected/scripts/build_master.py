"""Reproducible master builder: source extraction cache, bounded concurrency, atomic CSV output."""
import concurrent.futures,csv,hashlib,json,re,time
from discover_sources import P,doc
from extract_master import FIELDS,generic,detail
from extra_extract import structured
from extract_documents import document_rows
cache=P/'intermediate/parsed_cache';cache.mkdir(exist_ok=True)
parserhash=hashlib.sha256(b''.join((P/f).read_bytes() for f in ['scripts/extract_master.py','scripts/extra_extract.py','scripts/collect_official.py'])).hexdigest()[:16]
rs=json.loads((P/'metadata/merged_manifest.json').read_text(encoding='utf-8'));jobs=[];seen=set()
for r in rs:
 for s in r['fetched_pages']:
  if s['mime']!='text/html' or (r['brand'],s['source_file']) in seen:continue
  seen.add((r['brand'],s['source_file']))
  if r['brand'] in ['본죽','본죽&비빔밥','본도시락']:continue
  jobs.append((r,s))
def parse(job):
 r,s=job;cid=hashlib.sha256((r['brand']+s['sha256']+parserhash).encode()).hexdigest();cp=cache/(cid+'.json')
 if cp.exists():return json.loads(cp.read_text(encoding='utf-8'))
 try:
  d=doc((P/s['source_file']).read_bytes());out=generic(r,s,d)+detail(r,s,d)+structured(r,s,d)
  if r['brand']=='교촌치킨':
   for a in out:a['notes']+=' Official table states shared-manufacturing-facility indications are omitted.'
  result={'rows':out,'brand':r['brand'],'url':s['url'],'source_file':s['source_file']}
 except Exception as e:result={'rows':[],'brand':r['brand'],'url':s['url'],'error':str(e)[:200]}
 cp.write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8');return result
out=[];diag=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
 for i,res in enumerate(pool.map(parse,jobs),1):
  out+=res.pop('rows');diag.append(res)
  if i%100==0:print('HTML sources',i,'/',len(jobs),'rows',len(out),flush=True)
out+=document_rows(rs)
if (P/'intermediate/user_batch_rows.json').exists():out+=json.loads((P/'intermediate/user_batch_rows.json').read_text(encoding='utf-8'))
if (P/'intermediate/user_batch2_rows.json').exists():out+=json.loads((P/'intermediate/user_batch2_rows.json').read_text(encoding='utf-8'))
if (P/'intermediate/user_batch3_rows.json').exists():out+=json.loads((P/'intermediate/user_batch3_rows.json').read_text(encoding='utf-8'))
if (P/'intermediate/user_batch4_rows.json').exists():out+=json.loads((P/'intermediate/user_batch4_rows.json').read_text(encoding='utf-8'))
if (P/'intermediate/user_batch5_rows.json').exists():out+=json.loads((P/'intermediate/user_batch5_rows.json').read_text(encoding='utf-8'))
if (P/'metadata/scope_exclusions.json').exists():
 excluded=set(json.loads((P/'metadata/scope_exclusions.json').read_text(encoding='utf-8'))['excluded_brands']);out=[r for r in out if r['brand'] not in excluded]
from finalize_easy_collection import select_easy
out=select_easy(out)
unique={}
updated_brands={a['brand'] for a in json.loads((P/'intermediate/user_batch_rows.json').read_text(encoding='utf-8'))} if (P/'intermediate/user_batch_rows.json').exists() else set()
if (P/'intermediate/user_batch2_rows.json').exists():updated_brands.update(a['brand'] for a in json.loads((P/'intermediate/user_batch2_rows.json').read_text(encoding='utf-8')))
if (P/'intermediate/user_batch3_rows.json').exists():updated_brands.update(a['brand'] for a in json.loads((P/'intermediate/user_batch3_rows.json').read_text(encoding='utf-8')))
if (P/'intermediate/user_batch4_rows.json').exists():updated_brands.update(a['brand'] for a in json.loads((P/'intermediate/user_batch4_rows.json').read_text(encoding='utf-8')))
if (P/'intermediate/user_batch5_rows.json').exists():updated_brands.update(a['brand'] for a in json.loads((P/'intermediate/user_batch5_rows.json').read_text(encoding='utf-8')))
known_names={(a['brand'],re.sub(r'\s+','',a['menu_name_raw'])) for a in out if a['allergen_status'] not in ['unknown','user_supplied_unverified']}
for a in out:
 if a['brand'] in updated_brands and a['allergen_status']=='unknown' and (a['brand'],re.sub(r'\s+','',a['menu_name_raw'])) in known_names:continue
 a['menu_name_raw']=re.sub(r'\s+',' ',a['menu_name_raw']).strip()
 identity=(a['brand'],a['menu_name_raw'],a['source_subcategory'],a['allergens_contains_raw'],a['allergens_cross_contact_raw'],a['components_allergens_raw'])
 if identity not in unique:unique[identity]=a
out=list(unique.values())
for a in out:
 a['menu_id']=hashlib.sha256(json.dumps([a['brand'],a['menu_name_raw'],a['source_sha256'],a['evidence_locator']],ensure_ascii=False).encode()).hexdigest()[:20]
 if a.get('size_configuration'):a['notes']+=' Source configuration: '+a['size_configuration']
# The imported revision replaces its six brands after extraction/ID generation.
# Its stable supplied IDs and CSV evidence pointers must survive rebuilds.
if (P/'intermediate/user_six_brand_overlay_rows.json').exists():
 imported=json.loads((P/'intermediate/user_six_brand_overlay_rows.json').read_text(encoding='utf-8'));import_brands={r['brand'] for r in imported}
 out=[r for r in out if r['brand'] not in import_brands]+[r for r in imported if r['brand'] not in excluded]
from readability_cleanup import clean_rows,READABLE_FIELDS
out,_,_=clean_rows(out)
out.sort(key=lambda a:(a['brand'],a['menu_name_raw']))
assert len({a['menu_id'] for a in out})==len(out),'ID collision'
cols=READABLE_FIELDS;target=P/'프랜차이즈_알레르기정보_데이터.csv';temp=target.with_suffix('.tmp')
with temp.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(out)
temp.replace(target)
(P/'intermediate/extraction_diagnostics.json').write_text(json.dumps(diag,ensure_ascii=False,indent=2),encoding='utf-8')
counts={}
for a in out:counts[a['brand']]=counts.get(a['brand'],0)+1
print(json.dumps({'rows':len(out),'counts':counts},ensure_ascii=False),flush=True)
