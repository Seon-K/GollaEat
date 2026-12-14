import json,hashlib,urllib.parse,time
from discover_sources import P,cached,permitted,NOW
jobs=[('본죽','https://api.bonif.co.kr/brand/v1/menu?brdCd=BF101'),('본죽&비빔밥','https://api.bonif.co.kr/brand/v1/menu?brdCd=BF102'),('본도시락','https://api.bonif.co.kr/brand/v1/menu?brdCd=BF104'),('굽네','https://cdn.goob-ne.com/goobne/resources/assets/images/menu_info/260825_notice_2.svg'),('청년다방','https://youngdabang.com/img/page/menu/01/allergie_table_251120.jpg')]
out=[]
def fetch(brand,u):
 ok,why=permitted(u)
 if not ok:print(brand,why);return
 try:
  raw,final,mime,ch=cached(u);sha=hashlib.sha256(raw).hexdigest();ext='.xml' if raw.lstrip().startswith(b'<ResultData') else '.json' if 'json' in mime else '.svg' if 'svg' in mime or '.svg' in u else '.jpg' if mime.startswith('image/') else '.html';p=P/'sources'/('extra_'+sha[:16]+ext);p.write_bytes(raw)
  s={'brand':brand,'url':final,'source_file':str(p.relative_to(P)).replace('\\','/'),'mime':mime,'sha256':sha,'retrieved_at':NOW};out.append(s);print(brand,final,len(raw),flush=True)
  return raw
 except Exception as e:print(brand,type(e).__name__,str(e)[:150])
for brand,u in jobs:
 raw=fetch(brand,u)
 if raw and 'brand/v1/menu?' in u:
  data=json.loads(raw) if raw.lstrip().startswith(b'{') else None
  def ids(x):
   if isinstance(x,dict):
    if x.get('cmdtIdx'):yield str(x['cmdtIdx'])
    for v in x.values():yield from ids(v)
   elif isinstance(x,list):
    for v in x:yield from ids(v)
  for i in dict.fromkeys(ids(data) if data else __import__('lxml').etree.fromstring(raw).xpath('//cmdtIdx/text()')):
   fetch(brand,'https://api.bonif.co.kr/brand/v1/menu/detail?'+urllib.parse.urlsplit(u).query+'&cmdtIdx='+i);time.sleep(.15)
(P/'metadata/extra_sources.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
