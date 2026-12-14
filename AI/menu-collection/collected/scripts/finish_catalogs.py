import concurrent.futures,json,re,urllib.parse,hashlib,time
from discover_sources import P,doc,links,cached,permitted,NOW
rs=json.loads((P/'metadata/merged_manifest.json').read_text(encoding='utf-8'));out=[]
extras={'피자헛':['https://www.pizzahut.co.kr/popup/popup_allergy.do'],'던킨':['https://www.dunkindonuts.co.kr/index.php/menu/view?cat=1&id=5933&sub=3'],'프랭크버거':['https://frankburger.co.kr/img/page/2022_menu/01/ingredient.jpg?2'],'이삭토스트':['https://isaac-toast.co.kr/community/notice.php?code=notice&page=1']}
targets=set(extras)|{'파리바게뜨','배스킨라빈스','공차','가마치통닭'}
def wanted(b,a):
 u=a['url']
 if b=='파리바게뜨':return '/product/' in u
 if b=='배스킨라빈스':return '/menu/view.php?' in u
 if b=='공차':return '/brand/menu/product_detail?' in u
 if b=='가마치통닭':return bool(re.search(r'/b/menu/\d+(?:$|\?)',u))
 if b=='던킨':return '/menu/' in u
 if b=='이삭토스트':return 'notice.php' in u and ('메뉴 정보' in a['text'] or 'code=notice&page=1' in u)
 return False
def run(r):
 b=r['brand'];seen={s['url'] for s in r['fetched_pages']};q=list(extras.get(b,[]));aa=list(r['relevant_links'])
 for s in r['fetched_pages']:
  if s['mime']=='text/html':
   try:aa+=links((P/s['source_file']).read_bytes(),s['url'])
   except Exception:pass
 q += [a['url'] for a in aa if wanted(b,a)];q=list(dict.fromkeys(q));n=0
 while q and n<650:
  u=q.pop(0)
  if u in seen:continue
  seen.add(u);ok,why=permitted(u)
  if not ok:r['fetch_errors'].append({'url':u,'error':why,'kind':'policy_review'});continue
  n+=1
  try:
   raw,final,mime,ch=cached(u);sha=hashlib.sha256(raw).hexdigest();ext='.pdf' if 'pdf' in mime else '.jpg' if mime.startswith('image/') else '.html';p=P/'sources'/f'{r["selection_number"]:02}_{sha[:16]}{ext}';p.write_bytes(raw)
   s={'url':final,'source_file':str(p.relative_to(P)).replace('\\','/'),'mime':mime,'sha256':sha,'retrieved_at':NOW};r['fetched_pages'].append(s)
   if ext=='.html':
    found=links(raw,final);q += [a['url'] for a in found if wanted(b,a) and a['url'] not in seen];r['relevant_links']+=found
   time.sleep(.15)
  except Exception as e:r['fetch_errors'].append({'url':u,'error':str(e)[:180],'kind':'fetch_failed'})
 print(b,n,len(r['fetched_pages']),flush=True)
 r['detail_queue_remaining']=len(set(q)-seen)
 (P/f'intermediate/finish_{r["selection_number"]:02}.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
 return r
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 for r in ex.map(run,[r for r in rs if r['brand'] in targets]):out.append(r)
(P/'intermediate/finish_discovery.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
