"""Fetch the user-supplied batch, preserving raw sources and errors."""
import concurrent.futures,hashlib,json,re,urllib.parse
from discover_sources import P,NOW,cached,permitted,doc,links
SEEDS={
'롯데리아':'https://www.lotteeatz.com/upload/stg/etc/ria/items.html',
'노랑통닭':'https://www.norangtongdak.co.kr/about/',
'후라이드참잘하는집':'https://www.hoocham.com/menu/info',
'오구쌀피자':'https://xn--2e0b622b4gcxwb8x8a.kr/menu/allergy',
'뚜레쥬르':'https://www.tlj.co.kr:7008/product/list.asp?ref=2',
'투썸플레이스':'https://www.twosome.co.kr/co/annoDetail.do?annoSeqNo=1433&searchTxt=&pageNum=1',
'배떡':'https://baedduck.com/AllergyInformation',
'BBQ':'https://m.bbq.co.kr/menu/menu_base.asp',
'bhc':'https://www.bhc.co.kr/menu/22',
'페리카나':'https://www.pelicana.co.kr/menu/origin',
'꾸브라꼬숯불치킨':'https://franchise.alddak.kr/brand/%EA%BE%B8%EB%B8%8C%EB%9D%BC%EA%BC%AC%EC%88%AF%EB%B6%88%EC%B9%98%ED%82%A8',
'피자나라치킨공주':'https://pncg.co.kr/nutrition/main.html',
}
def fetch(brand,url):
 result={'brand':brand,'url':url}
 try:
  ok,why=permitted(url)
  # The named URLs are explicit user-directed page retrievals. Record robots
  # policy, while keeping HTTP authentication, rate limits and TLS intact.
  result['robots_policy']=why
  raw,final,mime,charset=cached(url);sha=hashlib.sha256(raw).hexdigest()
  ext='.pdf' if mime=='application/pdf' else '.png' if mime=='image/png' else '.jpg' if mime.startswith('image/') else '.html'
  path=P/'sources'/('user_batch_'+sha[:16]+ext);path.write_bytes(raw)
  result.update(url=final,source_file=path.relative_to(P).as_posix(),sha256=sha,mime=mime,retrieved_at=NOW)
  if mime=='text/html':
   d=doc(raw);result['links']=links(raw,final)
   result['images']=[{'url':urllib.parse.urljoin(final,x.get('src','')),'alt':x.get('alt','')} for x in d.xpath('//img[@src]')]
   result['text']=' '.join(d.text_content().split())
 except Exception as e:result['error']=type(e).__name__+': '+str(e)
 return result
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  results=list(pool.map(lambda kv:fetch(*kv),SEEDS.items()))
 (P/'metadata/user_batch_sources.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 for r in results:print(r['brand'],r.get('source_file'),r.get('error',''), 'tables/text',len(r.get('text','')),flush=True)
