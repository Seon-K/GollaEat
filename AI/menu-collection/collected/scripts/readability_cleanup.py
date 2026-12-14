"""Source-backed corrections and conservative normalization; no ingredient inference."""
import collections,copy,csv,hashlib,json,re,unicodedata
from lxml import etree,html
from discover_sources import P,NOW,doc

READABLE_FIELDS=['brand','menu_name_raw','source_subcategory','allergens_contains_raw','allergens_contains_normalized','allergen_status','source_url','category','allergen_declaration_scope','components_allergens_raw','allergens_cross_contact_raw','verification_status','ingredients_raw','ingredient_scope','description_raw','sauce_info_raw','topping_info_raw','set_components_raw','source_reference_date','collected_at','source_file','source_sha256','evidence_locator','notes','menu_id']
ALIASES={
 '난류':['난류','계란','달걀','알류'],'우유':['우유'],'메밀':['메밀'],'땅콩':['땅콩'],'대두':['대두'],'밀':['밀'],
 '고등어':['고등어'],'게':['게'],'새우':['새우'],'돼지고기':['돼지고기','돼지 고기'],'복숭아':['복숭아'],'토마토':['토마토'],
 '아황산류':['아황산류','아황 산염','아황산염','이산화황'],'호두':['호두'],'닭고기':['닭고기','닭'],
 '쇠고기':['쇠고기','소고기'],'오징어':['오징어'],'조개류':['조개류','조개','굴','전복','홍합','가리비','바지락'],'잣':['잣']}
EXTRA=['아몬드','캐슈넛','헤이즐넛','코코넛','견과류','참깨','사과','바질','마늘','양파','어묵','계피','옥수수']
def annotate(row,message):
 if message not in row['notes']:row['notes']+=' '+message
def norm_name(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
def normalize_allergens(raw):
 value=re.sub(r'\s+',' ',unicodedata.normalize('NFKC',raw)).strip()
 value=re.sub(r'(?<=[가-힣])함유',' 함유',value)
 if value in ['', '-', '–','―','없음','해당없음','해당 없음']:return '', 'empty_or_source_unmarked'
 value=re.sub(r'기타\s*표시\s*[:：]','',value)
 if re.search(r'[:：]|성분표\s*참조|소스\s*(?:\([^)]*\))?\s*-',value):return '', 'component_or_variant_text_not_unioned'
 found=[]
 for canonical,aliases in ALIASES.items():
  # Whitespace/qualifier/list punctuation delimit declared names; do not match
  # 밀 inside 메밀, 게 inside 조개, or labels inside menu/sauce names.
  if any(re.search(r'(?<![가-힣])'+re.escape(alias)+r'(?![가-힣])',value) for alias in aliases):found.append(canonical)
 for extra in EXTRA:
  if re.search(r'(?<![가-힣])'+re.escape(extra)+r'(?![가-힣])',value):found.append(extra)
 return ', '.join(found), 'explicit_labels_normalized' if found else 'unmapped_source_text'

def clean_rows(input_rows):
 rows=copy.deepcopy(input_rows);before={r['menu_id']:copy.deepcopy(r) for r in rows};bonfiles={};pizza_sources={};removed=[];stats=collections.Counter();normalization_skipped=[]
 # Preserve physical row positions instead of expanding colspan category headings.
 for row in rows:
  if row['brand'] not in ['본죽','본죽&비빔밥','본도시락'] or not re.search(r'API allergyText table\[\d+\]/tr\[\d+\]',row['evidence_locator']):continue
  source=row['source_file']
  if source not in bonfiles:
   root=etree.fromstring((P/source).read_bytes());parts=root.xpath('//allergyText');assert parts
   d=html.fromstring(parts[0].text);lookup={}
   for ti,t in enumerate(d.xpath('//table'),1):
    group=''
    for i,tr in enumerate(t.xpath('.//tr'),1):
     cells=tr.xpath('./td|./th');texts=[' '.join(c.text_content().split()) for c in cells]
     heading=len(cells)==1 and int(cells[0].get('colspan','1'))>=3
     if heading and texts[0] and not texts[0].startswith(('*','※')):group=texts[0]
     lookup[(ti,i)]={'heading':heading,'name':texts[0] if texts else '', 'group':group}
   bonfiles[source]=lookup
  m=re.search(r'API allergyText table\[(\d+)\]/tr\[(\d+)\]',row['evidence_locator']);info=bonfiles[source][(int(m[1]),int(m[2]))]
  if info['heading']:
   assert row['menu_name_raw']==info['name']==row['allergens_contains_raw']
   removed.append(row);stats['removed_category_headers']+=1;continue
  assert norm_name(row['menu_name_raw'])==norm_name(info['name'])
  if info['group'] and row['source_subcategory']!=info['group']:
   row['source_subcategory']=info['group'];annotate(row,'정리: API 원문에서 해당 메뉴 앞의 분류 제목을 source_subcategory로 복원함. 분류 구조만 대조했으며 성분 원문은 변경하지 않음.');stats['bon_subcategories_restored']+=1
 removed_ids={r['menu_id'] for r in removed};rows=[r for r in rows if r['menu_id'] not in removed_ids]
 for row in rows:
  raw=row['allergens_contains_raw']
  if row['brand']=='파리바게뜨' and '카페인' in raw:
   annotate(row,'정리: 알레르기 칸에서 옮긴 카페인 주의문구 원문: '+raw)
   row['allergens_contains_raw']='';row['allergen_status']='unknown';stats['caffeine_notices_moved']+=1
  if row['brand']=='명랑핫도그' and ('성분표 참조' in raw or raw.startswith('(해당 영양성분')):
   annotate(row,'정리: 알레르기 칸에서 옮긴 참조/적용 안내 원문: '+raw)
   row['allergens_contains_raw']='';row['allergen_status']='reference_only' if '성분표 참조' in raw else 'scope_notice_only';stats['reference_or_scope_notices_moved']+=1
  if row['brand']=='피자헛':
   match=re.fullmatch(r'table\[1\]/tr\[(\d+)\]',row['evidence_locator'])
   if match:
    source=row['source_file']
    if source not in pizza_sources:pizza_sources[source]=doc((P/source).read_bytes()).xpath('//table[1]//tr')
    cells=pizza_sources[source][int(match[1])-1].xpath('./td|./th');assert len(cells)==3
    values=[' '.join(c.text_content().split()) for c in cells];assert norm_name(values[0])==norm_name(row['menu_name_raw'])
    edge=values[1]
    if edge:
     label='피자 / 엣지: '+edge
     if row['source_subcategory']!=label:row['source_subcategory']=label;stats['pizza_edge_scopes_exposed']+=1
     row['allergen_declaration_scope']='menu_variant'
     annotate(row,'정리: 원문 엣지명을 source_subcategory에 명시함. 엣지 차이가 있는 메뉴를 일괄 중복 삭제하지 않았음.')
  normalized,reason=normalize_allergens(row['allergens_contains_raw']);row['allergens_contains_normalized']=normalized
  if normalized:stats['normalized_nonempty_rows']+=1
  if reason in ['component_or_variant_text_not_unioned','unmapped_source_text']:
   normalization_skipped.append({'menu_id':row['menu_id'],'brand':row['brand'],'menu_name_raw':row['menu_name_raw'],'raw':row['allergens_contains_raw'],'reason':reason})
   annotate(row,'정규화: 구성품·맛별 복합 표시 또는 성분 외 문구는 자동 합산/추론하지 않으므로 표준화 칸을 비워 두고 원문을 보존함.')
  if normalized and any(x in normalized.split(', ') for x in EXTRA):annotate(row,'정규화: 원문에 명시된 기타 성분명도 보존함. 견과류·참깨 등 기타 성분을 19종 표준 범주로 임의 치환하지 않음.')
 changes=[]
 for row in rows:
  old=before[row['menu_id']];diff={k:{'before':old.get(k,''),'after':v} for k,v in row.items() if old.get(k,'')!=v}
  if diff:changes.append({'menu_id':row['menu_id'],'brand':row['brand'],'menu_name_raw':row['menu_name_raw'],'changes':diff})
 return sorted(rows,key=lambda r:(r['brand'],r['menu_name_raw'])),dict(stats),{'removed_rows':removed,'row_changes':changes,'normalization_skipped':normalization_skipped}

def apply():
 path=P/'프랜차이즈_알레르기정보_데이터.csv'
 with path.open(encoding='utf-8-sig',newline='') as f:original=list(csv.DictReader(f))
 backup=P/'backups/before_readability_cleanup.json'
 if not backup.exists():backup.write_text(json.dumps(original,ensure_ascii=False,indent=2),encoding='utf-8')
 elif 'allergens_contains_normalized' in original[0]:original=json.loads(backup.read_text(encoding='utf-8'))
 rows,stats,changes=clean_rows(original)
 assert len(READABLE_FIELDS)==25 and set(READABLE_FIELDS)==set(rows[0])
 assert len({r['menu_id'] for r in rows})==len(rows)
 again,_,_=clean_rows(rows);assert again==rows,'Cleanup must be idempotent'
 if 'allergens_contains_normalized' not in original[0]:
  assert stats.get('removed_category_headers')==38
  assert stats.get('caffeine_notices_moved')==3 and stats.get('reference_or_scope_notices_moved')==9
  assert len(rows)==len(original)-38
 before_by={r['menu_id']:r for r in original}
 moved={x['menu_id'] for x in changes['row_changes'] if 'allergens_contains_raw' in x['changes']}
 for r in rows:
  old=before_by[r['menu_id']]
  for key in ['brand','menu_name_raw','ingredients_raw','ingredient_scope','source_url','source_file','source_sha256','evidence_locator','allergens_cross_contact_raw','components_allergens_raw']:assert r[key]==old[key],(key,r['menu_id'])
  if r['menu_id'] not in moved:assert r['allergens_contains_raw']==old['allergens_contains_raw']
 temp=path.with_suffix('.tmp')
 with temp.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=READABLE_FIELDS);w.writeheader();w.writerows(rows)
 temp.replace(path)
 for name,value in [('intermediate/readability_cleanup_changes.json',changes),('metadata/allergen_normalization_rules.json',{'version':1,'aliases':ALIASES,'additional_named_labels_preserved':EXTRA,'source_field':'allergens_contains_raw','target_field':'allergens_contains_normalized','not_used':['ingredients_raw','allergens_cross_contact_raw','components_allergens_raw'],'blank_meaning':'원문 미표시/미확인/복합 적용 범위/분류 불가를 포함하며 알레르기 없음이 아님','rule':'명시된 성분명만 표준화. 원문 보존. 구성품/맛별 표시를 자동 합산하지 않음.'})]:
  (P/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
 summary=dict(stats,updated_at=NOW,before_rows=len(original),after_rows=len(rows),brands=len({r['brand'] for r in rows}),columns=25,normalization_skipped_rows=len(changes['normalization_skipped']),master_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
 (P/'metadata/readability_cleanup_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False),flush=True)
if __name__=='__main__':apply()
