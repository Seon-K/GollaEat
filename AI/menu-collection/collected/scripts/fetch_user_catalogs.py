import concurrent.futures,json,re
from collect_user_batch import fetch
from discover_sources import P
out=[]
def get(b,u):
 s=fetch(b,u);out.append(s);return s
get('bhc','https://www.bhc.co.kr/api/v1/web/categories/list')
for c in ['22','23','1','47','50']:get('bhc','https://www.bhc.co.kr/api/v1/web/categories/'+c+'/products')
get('페리카나','https://www.pelicana.co.kr/api/goods/allergie')
get('페리카나','https://www.pelicana.co.kr/api/goods/ingredient')
get('BBQ','https://franchise.alddak.kr/brand/BBQ')
ids=set()
first=next(s for s in json.loads((P/'metadata/user_batch_sources.json').read_text(encoding='utf-8')) if s['brand']=='뚜레쥬르')
ids.update(re.findall(r"viewDetail\('([0-9]+)'\)",(P/first['source_file']).read_bytes().decode('cp949')))
for page in range(2,51):
 s=get('뚜레쥬르',f'https://www.tlj.co.kr:7008/product/list_ajax.asp?ref=2&cg_num=&page={page}')
 if s.get('error'):break
 t=(P/s['source_file']).read_bytes().decode('cp949');found=set(re.findall(r"viewDetail\('([0-9]+)'\)",t))
 if not found:break
 ids.update(found)
 print('TLJ list',page,'products',len(ids),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for s in pool.map(lambda i:fetch('뚜레쥬르',f'https://www.tlj.co.kr:7008/product/detail.asp?prod_num={i}&ref=2'),sorted(ids)):
  out.append(s)
  if len(out)%25==0:print('Saved followups',len(out),flush=True)
(P/'intermediate/user_batch_catalogs.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for s in out:
 if s.get('error'):print('ERROR',s['brand'],s['url'],s['error'],flush=True)
print('DONE',len(out),flush=True)
