"""Strict official-source extraction. Ambiguous structures are left unextracted."""
import csv,datetime,hashlib,json,pathlib,re,sys
from lxml import html,etree
from discover_sources import P,doc
from collect_official import FIELDS,expand
sys.stdout.reconfigure(encoding='utf-8')
NOW=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')
FIELDS=list(dict.fromkeys(FIELDS+['evidence_locator','allergen_declaration_scope','components_allergens_raw']))
def txt(e):return re.sub(r'\s+',' ',' '.join(e.itertext())).strip()
def key(s):return re.sub(r'\s+','',s)
def grid(t):
    result=[]
    for tr in t.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr'):
        cells=[]
        for c in tr.xpath('./th|./td'):
            cells.append({'text':txt(c),'rowspan':max(1,int(c.get('rowspan','1'))),'colspan':max(1,int(c.get('colspan','1')))})
        result.append(cells)
    return expand(result)
def base(r,s,name,allergens='',cross='',locator='',scope='menu'):
    a=dict.fromkeys(FIELDS,'');a.update(brand=r['brand'],category=r['category'],menu_name_raw=name,allergens_contains_raw=allergens,allergens_cross_contact_raw=cross,allergen_status='source_dash' if allergens in ('-','―','–') else 'listed' if allergens else 'unknown',ingredient_scope='not_collected',source_url=s['url'],source_reference_date='',collected_at=s.get('retrieved_at',NOW),source_file=s['source_file'],source_sha256=s['sha256'],verification_status='auto_extracted_pending_review',evidence_locator=locator,allergen_declaration_scope=scope,notes='Source declarations only. Missing values do not mean absence. Current sale status and full-menu coverage are not verified.')
    return a
def ismenu(s):return bool(s and len(s)<150 and not s.startswith(('※','*','주)','알레르기','제조시설')) and not re.match(r'^\d+[.]?$',s))
def generic(r,s,d):
    out=[]
    for ti,t in enumerate(d.xpath('//table'),1):
        g=grid(t)
        for hi,h in enumerate(g[:5]):
            ni=next((i for i,c in enumerate(h) if re.fullmatch(r'(제품|메뉴|상품)(명|이름)?',key(c))),None)
            aa=[i for i,c in enumerate(h) if re.search(r'알레르|알러',c)]
            if ni is None or not aa:continue
            ai=aa[0];ci=aa[1] if len(aa)>1 else None
            for j,row in enumerate(g[hi+1:],hi+2):
                if len(row)<=max(ni,ai) or not ismenu(row[ni]):continue
                cross=row[ci] if ci is not None and len(row)>ci else ''
                a=base(r,s,row[ni],row[ai],cross,f'table[{ti}]/tr[{j}]')
                others=[c for i,c in enumerate(row[:ni]) if c];a['source_subcategory']=' / '.join(others)
                context={h[i]:v for i,v in enumerate(row) if i<len(h) and i not in (ni,ai,ci) and v}
                if context:a['notes']+=' Original row context: '+json.dumps(context,ensure_ascii=False)
                out.append(a)
            break
    return out
def detail(r,s,d):
    brand=r['brand'];out=[]
    if brand=='피자스쿨':
        titles=d.xpath('//h1|//h2[contains(@class,"post-title")]|//h1[contains(@class,"post-title")]')
        name=txt(titles[0]) if titles else ''
        for ti,t in enumerate(d.xpath('//table'),1):
            g=grid(t)
            if g and len(g[0])>=2 and key(g[0][0])=='알레르기유발물질' and ismenu(name):
                a=base(r,s,name,g[0][1],locator=f'table[{ti}]/tr[1]');a['components_allergens_raw']=json.dumps([{'component':row[0],'declaration':row[1]} for row in g[1:] if len(row)>=2],ensure_ascii=False);out.append(a)
    if brand=='한솥' and '/menu/menu_view/' in s['url']:
        names=d.xpath('//h3');name=next((txt(x) for x in names if txt(x)), '')
        markers=d.xpath('//*[self::h3 or self::h4][contains(normalize-space(.),"알레르기")]')
        for marker in markers:
            parent=marker.getparent()
            # Restrict to the allergen section, never neighbouring origin/nutrition blocks.
            decl=[]
            for dl in parent.xpath('.//dl'):
                dd=' '.join(txt(x) for x in dl.xpath('./dd'));dt=' '.join(txt(x) for x in dl.xpath('./dt'))
                if dt:decl.append((dt,dd))
            if not decl:continue
            direct=[n for n,v in decl if v=='포함'];cross=[n for n,v in decl if v=='가공/제조']
            if ismenu(name):
                a=base(r,s,name,', '.join(direct),', '.join(cross),locator='allergen section dl');a['notes']+=' Full per-allergen states: '+json.dumps(decl,ensure_ascii=False);out.append(a)
    if brand=='배스킨라빈스' and '/menu/view.php' in s['url']:
        labels=d.xpath('//dt[contains(.,"알레르기")]')
        titles=d.xpath('//h2[contains(@class,"menu-view-header__title")]');names=[txt(x) for x in titles if txt(x)]
        for label in labels:
            sib=label.getnext();al=txt(sib) if sib is not None else ''
            name=names[-1] if names else ''
            if ismenu(name) and al and len(al)<300:out.append(base(r,s,name,al,locator='allergen label following sibling'))
        if not out and names and ismenu(names[0]):out.append(base(r,s,names[0],locator='menu title; readable allergen declaration absent'))
    return out
def main():
    data=json.loads((P/'metadata/merged_manifest.json').read_text(encoding='utf-8'));out=[];diagnostics=[];seenfiles=set()
    for r in data:
        print('Extracting '+r['brand'],flush=True)
        for s in r['fetched_pages']:
            if s['mime']!='text/html' or (r['brand'],s['source_file']) in seenfiles:continue
            seenfiles.add((r['brand'],s['source_file']))
            if r['brand'] in ('본죽','본죽&비빔밥','본도시락'):
                code={'본죽':'BF101','본죽&비빔밥':'BF102','본도시락':'BF104'}[r['brand']]
                if 'brdCd=' in s['url'] and ('brdCd='+code) not in s['url']:continue
            try:
                d=doc((P/s['source_file']).read_bytes());rows=generic(r,s,d)+detail(r,s,d)
                from extra_extract import structured
                rows += structured(r,s,d)
                if r['brand']=='교촌치킨':
                    for a in rows:a['notes']+=' Official table states shared-manufacturing-facility indications are omitted.'
                for a in rows:
                    a['menu_name_raw']=re.sub(r'\s+',' ',a['menu_name_raw']).strip()
                    out.append(a)
                diagnostics.append({'brand':r['brand'],'url':s['url'],'rows':len(rows),'tables':len(d.xpath('//table'))})
            except Exception as e:diagnostics.append({'brand':r['brand'],'url':s['url'],'error':str(e)[:150]})
    from extract_documents import document_rows
    out += document_rows(data)
    from finalize_easy_collection import select_easy
    out = select_easy(out)
    # Keep conflicts, remove only identical declarations for the same menu/configuration.
    unique={}
    for a in out:
        ident=(a['brand'],a['menu_name_raw'],a['size_configuration'],a['allergens_contains_raw'],a['allergens_cross_contact_raw'],a['components_allergens_raw'])
        if ident not in unique:unique[ident]=a
    out=list(unique.values())
    for a in out:a['menu_id']=hashlib.sha256(json.dumps([a['brand'],a['menu_name_raw'],a['size_configuration'],a['source_sha256'],a['evidence_locator']],ensure_ascii=False).encode()).hexdigest()[:20]
    out.sort(key=lambda a:(a['brand'],a['menu_name_raw']))
    with (P/'프랜차이즈_알레르기정보_데이터.csv').open('w',encoding='utf-8-sig',newline='') as f:
        # Configuration stays in source evidence; omit the separate export column.
        for row in out:
            if row.get('size_configuration'):
                row['notes'] += ' Source configuration: ' + row['size_configuration']
        w=csv.DictWriter(f,fieldnames=[k for k in FIELDS if k != 'size_configuration'],extrasaction='ignore');w.writeheader();w.writerows(out)
    (P/'intermediate/extraction_diagnostics.json').write_text(json.dumps(diagnostics,ensure_ascii=False,indent=2),encoding='utf-8')
    counts={}
    for a in out:counts[a['brand']]=counts.get(a['brand'],0)+1
    print(json.dumps({'rows':len(out),'counts':counts},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
