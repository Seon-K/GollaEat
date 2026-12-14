"""Discover official URLs, then fetch allowed public official pages with a cache."""
import concurrent.futures, csv, datetime, hashlib, json, pathlib, re, sys, time
import urllib.request, urllib.error, urllib.parse, urllib.robotparser
from lxml import html
sys.stdout.reconfigure(encoding='utf-8')
P=pathlib.Path(__file__).resolve().parent.parent
NOW=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')
UA='CapstoneResearchCollector/0.1'
CACHE=P/'intermediate/discovery_cache';CACHE.mkdir(exist_ok=True)
RAW=P/'sources';RAW.mkdir(exist_ok=True)
def norm(s):return re.sub(r'[^가-힣a-z0-9]','',s.lower())
def request(url):
    u=urllib.parse.urlsplit(url)
    host=u.hostname.encode('idna').decode() if u.hostname else u.netloc
    if u.port:host+=':'+str(u.port)
    url=urllib.parse.urlunsplit((u.scheme,host,urllib.parse.quote(urllib.parse.unquote(u.path),safe='/:@'),urllib.parse.quote(urllib.parse.unquote(u.query),safe='=&?/:@,+%'),''))
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=18) as r:
        data=r.read(12_000_000);return data,r.geturl(),r.headers.get_content_type(),r.headers.get_content_charset()
def doc(data):
    try:return html.fromstring(data.decode('utf-8-sig'))
    except UnicodeDecodeError:
        return html.fromstring(data)
def cached(url):
    key=hashlib.sha256(url.encode()).hexdigest();meta=CACHE/(key+'.json');raw=CACHE/(key+'.bin')
    if meta.exists() and raw.exists():
        m=json.loads(meta.read_text(encoding='utf-8'));return raw.read_bytes(),m['final_url'],m['mime'],m['charset']
    data,final,mime,charset=request(url);raw.write_bytes(data)
    meta.write_text(json.dumps({'url':url,'final_url':final,'mime':mime,'charset':charset,'retrieved_at':NOW},ensure_ascii=False),encoding='utf-8')
    return data,final,mime,charset
def permitted(url):
    u=urllib.parse.urlsplit(url);robots=f'{u.scheme}://{u.netloc}/robots.txt'
    try:
        data,_,_,_=cached(robots)
        # Some servers return their HTML homepage for every missing path.
        if data.lstrip().startswith((b'<',b'<!')):return True,'robots_html_no_directives'
        rp=urllib.robotparser.RobotFileParser();rp.parse(data.decode('utf-8-sig',errors='replace').splitlines())
        return rp.can_fetch(UA,url),'robots_checked'
    except urllib.error.HTTPError as e:
        # RFC 9309 section 2.3.1.3: a 4xx robots response means unavailable,
        # not a Disallow directive. Do not retry a rate-limited server.
        return 400 <= e.code < 500 and e.code not in (401,429,451),f'robots_unavailable_http_{e.code}'
    except Exception as e:return False,'robots_unavailable:'+str(e)[:100]
def links(data,base):
    d=doc(data);out=[]
    for a in d.xpath('//a[@href]'):
        u=urllib.parse.urljoin(base,a.get('href'));t=' '.join(a.itertext()).strip()
        if u.startswith(('https://','http://')):out.append({'text':re.sub(r'\s+',' ',t)[:130],'url':u})
    return out
def main():
    brands=json.loads((P.parent/'analysis/selected_80_brands.json').read_text(encoding='utf-8'))
    existing=json.loads((P/'metadata/brand_source_registry.json').read_text(encoding='utf-8'))
    seeds={b['brand']:b['source_url'] for b in existing if b.get('source_url')}
    allowed,why=permitted('https://franchise.alddak.kr/')
    directory={}
    if allowed:
        data,base,_,_=cached('https://franchise.alddak.kr/')
        for a in links(data,base):
            if '/brand/' in a['url']:directory[norm(a['text'].lstrip('→'))]=a['url']
    aliases={'노브랜드버거':'노브랜드 버거','메가MGC커피':'메가커피','크리스피크림':'크리스피크림','동대문엽기떡볶이':'엽기떡볶이','오구쌀피자':'오구쌀피자','써브웨이':'서브웨이','고봉민김밥':'고봉민김밥인','원할머니보쌈족발':'원할머니보쌈','본죽&비빔밥':'본죽&비빔밥','명랑핫도그':'명랑시대쌀핫도그'}
    # Third-party pages supply navigation links only; never their allergen records.
    def discover(b):
        brand=b['brand'];entry=directory.get(norm(brand)) or directory.get(norm(aliases.get(brand,'')))
        r={'brand':brand,'category':b['category'],'selection_number':b['selection_number'],'official_url':seeds.get(brand,''),'discovery_url':entry or '', 'discovery_note':''}
        if entry:
            try:
                data,base,_,_=cached(entry)
                official=next((a['url'] for a in links(data,base) if '공식 홈페이지' in a['text']),None)
                if official:r['official_url']=official
            except Exception as e:r['discovery_note']=type(e).__name__+': '+str(e)[:150]
        elif not r['official_url']:r['discovery_note']='No matching official-link directory entry; web search required.'
        r['seed_urls']=list(dict.fromkeys([x for x in [seeds.get(brand),r['official_url']] if x]))
        return r
    out=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(discover,brands):out.append(r)
    (P/'metadata/source_discovery.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print('OFFICIAL_URLS',sum(bool(r['official_url']) for r in out),'DIRECTORY',len(directory),'POLICY',why,flush=True)
    def fetch(r):
        r['fetched_pages']=[];r['fetch_errors']=[];r['relevant_links']=[]
        for url in r['seed_urls']:
            ok,policy=permitted(url)
            if not ok:r['fetch_errors'].append({'url':url,'error':policy,'kind':'policy_review'});continue
            try:
                data,final,mime,charset=cached(url);digest=hashlib.sha256(data).hexdigest()
                suffix='.pdf' if 'pdf' in mime or final.lower().split('?')[0].endswith('.pdf') else '.html'
                path=RAW/f'{r["selection_number"]:02}_{digest[:16]}{suffix}';path.write_bytes(data)
                r['fetched_pages'].append({'url':final,'source_file':str(path.relative_to(P)).replace('\\','/'),'mime':mime,'sha256':digest,'retrieved_at':NOW})
                if suffix=='.html':
                    for a in links(data,final):
                        if re.search(r'알레르|알러|영양|메뉴|제품|상품|nutrition|allerg|ingredient|menu|product',a['text']+' '+a['url'],re.I):r['relevant_links'].append(a)
                time.sleep(.25)
            except Exception as e:r['fetch_errors'].append({'url':url,'error':type(e).__name__+': '+str(e)[:180],'kind':'fetch_failed'})
        return r
    fetched=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for r in pool.map(fetch,out):
            fetched.append(r);print(json.dumps({'brand':r['brand'],'pages':len(r['fetched_pages']),'errors':r['fetch_errors'],'links':len(r['relevant_links'])},ensure_ascii=False),flush=True)
            (P/'metadata/source_discovery_progress.json').write_text(json.dumps(fetched,ensure_ascii=False,indent=2),encoding='utf-8')
    (P/'metadata/source_discovery.json').write_text(json.dumps(fetched,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
