import json,re,urllib.parse,hashlib
from discover_sources import P,doc,cached,permitted,NOW
from extract_master import txt
rs=json.loads((P/'metadata/source_discovery.json').read_text(encoding='utf-8'));out=[]
for brand,needle in [('본죽','cmdtIdx=341'),('굽네','itemId=50156'),('페리카나','/menu/origin'),('맘스터치',''),('청년다방','menu_1')]:
 r=next(x for x in rs if x['brand']==brand);s=next(x for x in r['fetched_pages'] if needle in x['url']);d=doc((P/s['source_file']).read_bytes())
 for v in d.xpath('//script/@src|//link[@rel="stylesheet"]/@href'):
  if not re.search(r'menu|UI-MNU|app\.|main\.|allerg|sub_12|common',v,re.I):continue
  if v.startswith(('http','//')) and urllib.parse.urlsplit(urllib.parse.urljoin(s['url'],v)).hostname != urllib.parse.urlsplit(s['url']).hostname:continue
  u=urllib.parse.urljoin(s['url'],v)
  if not permitted(u)[0]:continue
  try:
   raw,final,mime,c=cached(u);p=P/'sources'/('script_'+hashlib.sha256(raw).hexdigest()[:16]+'.txt');p.write_bytes(raw);out.append({'brand':brand,'url':final,'path':str(p.relative_to(P))})
   text=raw.decode('utf-8',errors='replace');print(brand,u,len(raw))
   for pat in ['allerg','api/menu','cmdt','알레르','location','\.pdf']:
    mm=list(re.finditer(pat,text,re.I))
    for m in mm[:3]:print(text[max(0,m.start()-80):m.end()+180])
  except Exception as e:print(type(e).__name__,str(e)[:100])
(P/'metadata/script_sources.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
