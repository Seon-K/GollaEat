"""Collect official sources. No inferred ingredients or fuzzy menu matches."""
import csv, datetime, hashlib, json, pathlib, re, sys, urllib.request, urllib.error, urllib.robotparser
from html.parser import HTMLParser
from urllib.parse import urlsplit
sys.stdout.reconfigure(encoding='utf-8')
ROOT=pathlib.Path(__file__).resolve().parent.parent
ROOT.joinpath('sources').mkdir(exist_ok=True)
NOW=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')
UA='CapstoneResearchCollector/0.1'

class Tables(HTMLParser):
    def __init__(self):
        super().__init__(); self.tables=[]; self.table=None; self.row=None; self.cell=None; self.parts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='table' and self.table is None:self.table=[]
        elif tag=='tr' and self.table is not None:self.row=[]
        elif tag in ('td','th') and self.row is not None:self.cell={'text':[], 'rowspan':int(a.get('rowspan','1')), 'colspan':int(a.get('colspan','1'))}
        elif tag=='br' and self.cell is not None:self.cell['text'].append('\n')
    def handle_data(self,data):
        self.parts.append(data)
        if self.cell is not None:self.cell['text'].append(data)
    def handle_endtag(self,tag):
        if tag in ('td','th') and self.cell is not None:
            self.cell['text']=re.sub(r'[ \t\r\f\v]+',' ',''.join(self.cell['text'])).strip()
            self.row.append(self.cell);self.cell=None
        elif tag=='tr' and self.row is not None:
            self.table.append(self.row); self.row=None
        elif tag=='table' and self.table is not None:
            self.tables.append(self.table);self.table=None

def expand(table):
    carry={}; result=[]
    for raw in table:
        row=[]; c=0
        def carried():
            nonlocal c
            while c in carry:
                text,left=carry[c];row.append(text)
                if left<=1:del carry[c]
                else:carry[c]=(text,left-1)
                c+=1
        for cell in raw:
            carried()
            for _ in range(cell['colspan']):
                row.append(cell['text'])
                if cell['rowspan']>1:carry[c]=(cell['text'],cell['rowspan']-1)
                c+=1
        carried();result.append(row)
    return result

def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':UA})
    with urllib.request.urlopen(req,timeout=25) as response:
        data=response.read(15_000_000)
        return data,response.headers.get_content_type(),response.headers.get_content_charset(),response.geturl()

def allowed(url):
    u=urlsplit(url);robots=f'{u.scheme}://{u.netloc}/robots.txt'
    try:
        data,_,_,_=get(robots)
    except urllib.error.HTTPError as e:
        if e.code in (404,410):return True,'robots_not_present'
        return False,f'robots_http_{e.code}'
    except Exception as e:return False,'robots_fetch_failed:'+type(e).__name__
    p=urllib.robotparser.RobotFileParser();p.parse(data.decode('utf-8-sig',errors='replace').splitlines())
    return p.can_fetch(UA,url),'robots_checked'

FIELDS=['menu_id','brand','category','source_subcategory','menu_name_raw','size_configuration','description_raw','ingredients_raw','ingredient_scope','allergens_contains_raw','allergens_cross_contact_raw','allergen_status','sauce_info_raw','topping_info_raw','set_components_raw','source_url','source_reference_date','collected_at','source_file','source_sha256','verification_status','notes']

def parse(brand,category,html,url,path,digest):
    p=Tables();p.feed(html);alltext=' '.join(p.parts);records=[]
    date=''
    m=re.search(r'(20\d{2})\s*[.]\s*(\d{1,2})\s*[.]\s*(\d{1,2})\s*[.]?\s*기준',alltext)
    if m:date=f'{m[1]}-{int(m[2]):02}-{int(m[3]):02}'
    cross=''
    if brand=='롯데리아':
        m=re.search(r'※\s*조리제품은[\s\S]*?같은 조리기구를 사용하고 있습니다[.]?',alltext)
        if m:cross=m[0].strip()
    for table in p.tables:
        grid=expand(table)
        if not grid:continue
        header=next((r for r in grid[:5] if any('알레르기' in c for c in r)),None)
        if not header:continue
        if brand=='롯데리아' and not any('제품명' in c for c in header):continue
        if brand=='교촌치킨' and not any('제품명' in c for c in header):continue
        ni=next((i for i,c in enumerate(header) if '제품명' in c),None)
        ai=next((i for i,c in enumerate(header) if '알레르기' in c),None)
        ci=next((i for i,c in enumerate(header) if '구분' in c or '시리즈명' in c),None)
        if ni is None or ai is None:continue
        for row in grid[grid.index(header)+1:]:
            if len(row)<=max(ni,ai):continue
            name=row[ni].strip();allergen=row[ai].strip()
            if not name or '제품명'==name or name.startswith(('※','주)')):continue
            rec=dict.fromkeys(FIELDS,'');rec.update(brand=brand,category=category,menu_name_raw=name,source_subcategory=row[ci] if ci is not None and len(row)>ci else '',allergens_contains_raw=allergen,allergens_cross_contact_raw=cross,allergen_status='listed' if allergen not in ('','-') else 'source_dash' if allergen=='-' else 'unknown',ingredient_scope='not_collected',source_url=url,source_reference_date=date,collected_at=NOW,source_file=str(path.relative_to(ROOT)).replace('\\','/'),source_sha256=digest,verification_status='auto_extracted_pending_review',notes='Official table preserved. A dash is not interpreted as allergen-free. Serving, set and optional components need review.'+ (' Source states shared-manufacturing-facility indications are omitted.' if brand=='교촌치킨' else ''))
            rec['menu_id']=hashlib.sha256((brand+'\0'+name+'\0'+rec['size_configuration']+'\0'+url+'\0'+digest).encode()).hexdigest()[:20]
            records.append(rec)
    return records

def main():
    brands=json.loads((ROOT.parent/'analysis/selected_80_brands.json').read_text(encoding='utf-8'))
    known=json.loads((ROOT.parent/'analysis/brand_candidates.json').read_text(encoding='utf-8'))
    urls={b['brand']:b['source_url'] for b in known}
    urls.update({'본죽':'https://www.bonif.co.kr/brand/menu/detail?brdCd=BF101&cmdtIdx=341','본죽&비빔밥':'https://www.bonif.co.kr/brand/menu/detail?brdCd=BF102&cmdtIdx=250'})
    registry=[];log=[];records=[]
    target=ROOT/'프랜차이즈_알레르기정보_데이터.csv'
    if target.exists():
        with target.open(encoding='utf-8-sig',newline='') as f:records=list(csv.DictReader(f))
    for b in brands:
        brand=b['brand'];url=urls.get(brand,'')
        status='source_discovery_pending';n=0;error='';rawpath=''
        # Only reviewed parsers run; the remaining 78 sources stay in the explicit queue.
        if brand in ('롯데리아','교촌치킨'):
            try:
                ok,policy=allowed(url)
                if not ok:status='access_policy_review_needed';error=policy
                else:
                    data,mime,charset,final=get(url)
                    digest=hashlib.sha256(data).hexdigest();rawpath=ROOT/'sources'/f'{b["selection_number"]:02}_{digest[:16]}.html';rawpath.write_bytes(data)
                    text=data.decode(charset or ('utf-8' if brand=='롯데리아' else 'utf-8'),errors='strict')
                    extracted=parse(brand,b['category'],text,final,rawpath,digest)
                    if not extracted:status='parser_review_needed'
                    else:
                        status='extracted_pending_review';n=len(extracted)
                        records=[r for r in records if not (r['brand']==brand and r['source_url']==final)]+extracted
            except Exception as e:status='fetch_or_parse_failed';error=f'{type(e).__name__}: {e}'
            log.append({'brand':brand,'url':url,'collected_at':NOW,'status':status,'rows':n,'error':error})
            print(json.dumps(log[-1],ensure_ascii=False),flush=True)
        elif url:status='source_identified_extraction_pending'
        registry.append({'selection_number':b['selection_number'],'brand':brand,'category':b['category'],'source_url':url,'status':status,'rows_extracted_this_run':n,'error':error})
    assert len(registry)==80
    (ROOT/'metadata/brand_source_registry.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding='utf-8')
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        for row in records:
            if row.get('size_configuration'):
                row['notes'] += ' Source configuration: ' + row['size_configuration']
        w=csv.DictWriter(f,fieldnames=[k for k in FIELDS if k != 'size_configuration'],extrasaction='ignore');w.writeheader();w.writerows(records)
    with (ROOT/'metadata/collection_log.jsonl').open('a',encoding='utf-8') as f:
        for r in log:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    print(json.dumps({'total_menu_rows':len(records),'brands_queued':len(registry)},ensure_ascii=False))

if __name__=='__main__':main()
