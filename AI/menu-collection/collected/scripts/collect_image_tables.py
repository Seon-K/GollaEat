import concurrent.futures,json,re,urllib.parse,hashlib,time
from discover_sources import P,doc,cached,permitted,NOW
rs=json.loads((P/'metadata/merged_manifest.json').read_text(encoding='utf-8'));jobs=[]
for r in rs:
 if r['brand'] not in ['홍익돈까스','포케올데이','롤링파스타','써브웨이','뉴욕버거']:continue
 for s in r['fetched_pages']:
  if s['mime']!='text/html' or not re.search('allerg|sandwichAllergy|/main/item',s['url'],re.I):continue
  d=doc((P/s['source_file']).read_bytes())
  for e in d.xpath('//img[@src]'):
   u=urllib.parse.urljoin(s['url'],e.get('src',''));alt=e.get('alt','')
   wanted=('홍익돈까스'==r['brand'] and '/allergy_' in s['url'] and '/thumbnails/uploadedFiles/' in u) or ('포케올데이'==r['brand'] and 'files/attach/images/166/' in u and not alt) or ('뉴욕버거'==r['brand'] and '/infomation/' in u) or bool(re.search('allerg|알레르',u+alt,re.I))
   if wanted:jobs.append((r['brand'],r['selection_number'],u,s['url']))
jobs=list(dict.fromkeys(jobs));out=[]
def run(job):
 b,n,u,parent=job
 if not permitted(u)[0]:return
 try:
  raw,final,mime,ch=cached(u);sha=hashlib.sha256(raw).hexdigest();p=P/'sources'/f'{n:02}_{sha[:16]}.png';p.write_bytes(raw)
  return {'brand':b,'url':final,'parent_url':parent,'source_file':str(p.relative_to(P)).replace('\\','/'),'mime':mime,'sha256':sha,'retrieved_at':NOW}
 except Exception as e:print(b,str(e)[:90],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 for r in ex.map(run,jobs):
  if r:out.append(r)
(P/'metadata/image_sources.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('images',len(out),flush=True)
from PIL import Image
prep=[]
for i,s in enumerate(out):
 try:
  im=Image.open(P/s['source_file']).convert('RGB');w,h=im.size;scale=min(3,2000/w);tile=int(1800/scale)
  for j,y in enumerate(range(0,h,tile)):
   crop=im.crop((0,max(0,y-25),w,min(h,y+tile+25)));crop=crop.resize((round(crop.width*scale),round(crop.height*scale)));p=P/'previews'/f'ocr_{i}_{j}.png';crop.save(p);prep.append({'source':s,'input':str(p),'output':str(p.with_suffix('.json')),'scale':scale,'y_offset':max(0,y-25)})
 except Exception as e:print(e)
(P/'intermediate/ocr_jobs.json').write_text(json.dumps(prep,ensure_ascii=False,indent=2),encoding='utf-8');print('ocr_tiles',len(prep))
