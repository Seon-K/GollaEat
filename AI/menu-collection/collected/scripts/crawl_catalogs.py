import concurrent.futures,hashlib,json,pathlib,re,time,urllib.parse
from lxml import html
from discover_sources import P,NOW,cached,permitted,doc,links

OVERRIDES={
'60계치킨':['https://60chicken.com/','https://60chicken.com/bbs/content.php?co_id=menu'],
'파파존스':['https://pji.co.kr/'], '던킨':['https://www.dunkinhub.co.kr/'],
'요아정':['https://www.yoajung.co.kr/'], '이디야':['https://ediya.com/'],
'신전떡볶이':['https://sinjeon.co.kr/'], '동대문엽기떡볶이':['https://www.yupdduk.com/'],
'고봉민김밥':['https://www.kobongmin.com/renewal/main/main.php'],
'원할머니보쌈족발':['https://www.bossam.co.kr/'], '유가네':['https://yoogane.co.kr/'],
'미소야':['https://misoya.co.kr/','https://www.misoya.co.kr/menu'],
'백소정':['https://www.baeksojeong.com/'], '최고당돈가스':['https://www.choigodang.co.kr/'],
'홍콩반점':['https://www.theborn.co.kr/theborn_brand/홍콩반점/'],
'탕화쿵푸':['https://tanghuokungfu.co.kr/default/franchise/menu/menu.php'],
'파스타입니다':['https://xn--9i1b3b848d0wetmn0kd.com/'],
}

def cleanurl(u):
    return urllib.parse.urldefrag(u)[0]
def score(a):
    s=a['text']+' '+a['url']
    if re.search(r'알레르|알러|allerg|allergenic',s,re.I):return 100
    if re.search(r'영양|nutrition|ingredient|origin|원산지',s,re.I):return 70
    if re.search(r'menu|메뉴|제품|상품|product',s,re.I):return 20
    return 0
def samebrand(u,base):
    a=urllib.parse.urlsplit(u).hostname or ''; b=urllib.parse.urlsplit(base).hostname or ''
    return a.removeprefix('www.')==b.removeprefix('www.') or a.endswith('.'+b.removeprefix('www.'))

def crawl(r):
    pages=list(r['fetched_pages']);errors=list(r['fetch_errors']);assets=[];found=list(r['relevant_links'])
    fetched={cleanurl(p['url']) for p in pages};seen=set(fetched);queue=[]
    if r['brand'] in OVERRIDES:
        r['official_url']=OVERRIDES[r['brand']][0]
        queue.extend((u,0) for u in OVERRIDES[r['brand']])
    elif not pages and r['official_url'] and not any('robots_checked' in e['error'] or 'robots_http_403' in e['error'] for e in errors):
        queue.extend((u,0) for u in r['seed_urls'])
    ranked=sorted(found,key=score,reverse=True)
    queue.extend((a['url'],1) for a in ranked if score(a)>=70 and samebrand(a['url'],r['official_url']))
    queue.extend((a['url'],1) for a in ranked if score(a)==20 and samebrand(a['url'],r['official_url']))
    queue=list(dict.fromkeys((cleanurl(u),d) for u,d in queue))
    # Fetch discovery pages before product detail lists; follow explicit official links only.
    budget=16;used=0
    while queue and used<budget:
        url,depth=queue.pop(0)
        if url in seen:continue
        seen.add(url)
        if not url.startswith(('https://','http://')):continue
        if re.search(r'logout|login|store|shop|event|recruit|franchise|news|board.*(notice|event)',url,re.I) and not re.search(r'allerg|nutrition|menu',url,re.I):continue
        ok,why=permitted(url)
        if not ok:errors.append({'url':url,'error':why,'kind':'policy_review'});continue
        used+=1
        try:
            data,final,mime,charset=cached(url);digest=hashlib.sha256(data).hexdigest()
            ext='.pdf' if 'pdf' in mime else '.png' if 'image/png' in mime else '.jpg' if mime.startswith('image/') else '.html'
            path=P/'sources'/f'{r["selection_number"]:02}_{digest[:16]}{ext}';path.write_bytes(data)
            page={'url':final,'source_file':str(path.relative_to(P)).replace('\\','/'),'mime':mime,'sha256':digest,'retrieved_at':NOW,'discovery_depth':depth}
            if not any(p['source_file']==page['source_file'] and p['url']==page['url'] for p in pages):pages.append(page)
            if ext=='.html' and len(data)>10:
                d=doc(data);d.xpath('//script|//style')
                title=' '.join(d.xpath('//title/text()'));page['title']=title[:200]
                aa=links(data,final);found.extend(a for a in aa if score(a))
                # Public official PDF and image evidence, including tables linked in onclick handlers.
                for a in aa:
                    s=score(a)
                    if s>=70 and samebrand(a['url'],final):queue.insert(0,(cleanurl(a['url']),depth+1))
                    elif depth<2 and s and samebrand(a['url'],final):queue.append((cleanurl(a['url']),depth+1))
                for e in d.xpath('//*[@onclick]'):
                    for u in re.findall(r"['\"]([^'\"]+\.(?:pdf|jpg|png|jpeg)(?:\?[^'\"]*)?)['\"]",e.get('onclick',''),re.I):
                        au=urllib.parse.urljoin(final,u);label=' '.join(e.itertext())
                        assets.append({'url':au,'label':label,'parent_url':final})
                        if re.search(r'알레르|알러|allerg',label+u,re.I):queue.insert(0,(au,depth+1))
                for e in d.xpath('//img[@src]'):
                    src=e.get('src','');alt=e.get('alt','');par=e.getparent();near=' '.join(par.itertext()) if par is not None else ''
                    if re.search(r'알레르|알러|allerg',src+' '+alt+' '+near[:250],re.I):
                        au=urllib.parse.urljoin(final,src);assets.append({'url':au,'label':alt or near[:80],'parent_url':final})
                        queue.insert(0,(au,depth+1))
                for e in d.xpath('//*[@href]'):
                    u=urllib.parse.urljoin(final,e.get('href',''))
                    if re.search(r'\.pdf(?:\?|$)',u,re.I) and re.search(r'알레르|알러|영양|allerg|nutrition',u+' '.join(e.itertext()),re.I):
                        assets.append({'url':u,'label':' '.join(e.itertext())[:100],'parent_url':final});queue.insert(0,(u,depth+1))
            time.sleep(.2)
        except Exception as e:errors.append({'url':url,'error':type(e).__name__+': '+str(e)[:160],'kind':'fetch_failed'})
    r.update(fetched_pages=pages,fetch_errors=errors,relevant_links=list({a['url']:a for a in found}.values()),evidence_assets=list({a['url']:a for a in assets}.values()),remaining_discovered_urls=len(queue),crawl_budget_used=used)
    return r

def main():
    import sys;sys.stdout.reconfigure(encoding='utf-8')
    data=json.loads((P/'metadata/source_discovery.json').read_text(encoding='utf-8'));out=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for r in pool.map(crawl,data):
            out.append(r);print(json.dumps({'brand':r['brand'],'pages':len(r['fetched_pages']),'assets':len(r['evidence_assets']),'remaining_urls':r['remaining_discovered_urls']},ensure_ascii=False),flush=True)
            (P/'intermediate/catalog_crawl_progress.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    (P/'metadata/source_discovery.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
