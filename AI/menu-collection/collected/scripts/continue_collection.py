"""Continue public catalogs using explicit links; do not bypass robots or access controls."""
import concurrent.futures,hashlib,json,re,time,urllib.parse
from discover_sources import P,NOW,cached,permitted,doc,links
from crawl_catalogs import score,samebrand,cleanurl
EXTRA={'프랭크버거':['https://frankburger.co.kr/index_brand.html'],'공차':['https://www.gong-cha.co.kr/brand'],'샐러디':['https://salady.com/pdf/allergy.pdf?ver=261014','https://salady.com/pdf/nutrition.pdf?ver=260915'],'크리스피크림':['https://blog.lotteeatz.com/menu/icecream/'],'60계치킨':['https://60chicken.com:443/theme/basic/al.php']}
def discover(s):
 if s['mime']!='text/html':return []
 try:
  raw=(P/s['source_file']).read_bytes();d=doc(raw);aa=links(raw,s['url'])
  for e in d.xpath('//*[@onclick]'):
   for u in re.findall(r"['\"]((?:https?://|/|\.\./)[^'\"]+)['\"]",e.get('onclick','')):
    aa.append({'url':urllib.parse.urljoin(s['url'],u),'text':' '.join(e.itertext())})
  for e in d.xpath('//img|//a|//iframe'):
   for attr in ('src','data-src','data-original','href'):
    v=e.get(attr,'')
    if v and re.search(r'\.pdf(?:\?|$)|allerg|알레르|알러',v+' '+e.get('alt',''),re.I):aa.append({'url':urllib.parse.urljoin(s['url'],v),'text':e.get('alt','')+' allergy evidence'})
  for e in d.xpath('//meta[translate(@http-equiv,"REFSH","refsh")="refresh"]'):
   m=re.search(r'url=(.+)',e.get('content',''),re.I)
   if m:aa.append({'url':urllib.parse.urljoin(s['url'],m[1].strip(" '\"")),'text':'menu landing'})
  for e in d.xpath('//script[not(@src)]'):
   for m in re.finditer(r'(?:location(?:\.href)?\s*=|location\.(?:replace|assign)\()\s*[\'\"]([^\'\"]+)[\'\"]',e.text or ''):
    aa.append({'url':urllib.parse.urljoin(s['url'],m[1]),'text':'menu landing'})
  return aa
 except Exception:return []
def run(r):
 seen={cleanurl(s['url']) for s in r['fetched_pages']};q=list(EXTRA.get(r['brand'],[]));aa=list(r['relevant_links'])
 for s in r['fetched_pages']:aa+=discover(s)
 domains=[r['official_url']]+q+[s['url'] for s in r['fetched_pages']]
 def eligible(a):
  u=cleanurl(a['url'])
  if not u.startswith(('http://','https://')) or u in seen:return False
  if not any(samebrand(u,b) for b in domains):return False
  if re.search(r'login|logout|join|signup|facebook|instagram|naver|kakao',u,re.I):return False
  return score(a)>0 or re.search(r'index_brand|/brand/?$|/menu/|/products?/|/allergy',u,re.I)
 aa=list({a['url']:a for a in aa}.values());q += [a['url'] for a in sorted(aa,key=score,reverse=True) if eligible(a)]
 used=0
 while q and used<150:
  u=cleanurl(q.pop(0))
  if u in seen:continue
  seen.add(u)
  ok,why=permitted(u)
  if not ok:r['fetch_errors'].append({'url':u,'error':why,'kind':'policy_review'});continue
  used+=1
  try:
   data,final,mime,ch=cached(u);digest=hashlib.sha256(data).hexdigest();ext='.pdf' if 'pdf' in mime else '.png' if mime=='image/png' else '.jpg' if mime.startswith('image/') else '.html'
   p=P/'sources'/f'{r["selection_number"]:02}_{digest[:16]}{ext}';p.write_bytes(data)
   s={'url':final,'source_file':str(p.relative_to(P)).replace('\\','/'),'mime':mime,'sha256':digest,'retrieved_at':NOW}
   r['fetched_pages'].append(s)
   found=discover(s);aa+=found
   q += [a['url'] for a in sorted(found,key=score,reverse=True) if eligible(a)]
   time.sleep(.15)
  except Exception as e:r['fetch_errors'].append({'url':u,'error':type(e).__name__+': '+str(e)[:180],'kind':'fetch_failed'})
 r['relevant_links']=list({a['url']:a for a in aa if score(a)}.values());r['remaining_discovered_urls']=len({u for u in q if u not in seen});r['continued_fetches']=used
 print(json.dumps({'brand':r['brand'],'new_requests':used,'pages':len(r['fetched_pages']),'remaining':r['remaining_discovered_urls']},ensure_ascii=False),flush=True)
 return r
def main():
 rs=json.loads((P/'metadata/source_discovery.json').read_text(encoding='utf-8'));out=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for r in pool.map(run,rs):
   out.append(r);(P/'intermediate/continuation_progress.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 (P/'metadata/source_discovery.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
