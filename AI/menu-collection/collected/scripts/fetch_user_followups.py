import concurrent.futures,json,re,urllib.parse
from collect_user_batch import fetch
from discover_sources import P,doc
sources=json.loads((P/'metadata/user_batch_sources.json').read_text(encoding='utf-8'))
jobs=[('배떡','https://cdn.imweb.me/thumbnail/20260625/40128dbc39024.jpg'),('후라이드참잘하는집','https://www.hoocham.com/images/sub/menu_info.png')]
jobs += [('피자나라치킨공주','https://api.pncg.co.kr/api/menu-nutrition?menuCategoryType='+c) for c in ['pizza','chicken','side']]
for b,pattern in [('bhc',r'f9229|56c42|ec41def|5678d|4a986'),('페리카나',r'1fb53df|7eb9d03|6048c0c')]:
 s=next(x for x in sources if x['brand']==b);d=doc((P/s['source_file']).read_bytes())
 jobs += [(b,urllib.parse.urljoin(s['url'],u)) for u in d.xpath('//script/@src') if re.search(pattern,u)]
jobs += [('뚜레쥬르','https://www.tlj.co.kr:7008/product/detail.asp?prod_num=5622&ref=2')]
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:out=list(pool.map(lambda j:fetch(*j),jobs))
(P/'intermediate/user_batch_followups.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for s in out:print(s['brand'],s['url'],s.get('source_file',''),s.get('error',''),flush=True)
