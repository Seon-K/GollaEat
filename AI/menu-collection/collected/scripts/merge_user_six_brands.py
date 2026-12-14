"""Merge the supplied six-brand revision; preserve the exact import as evidence."""
import collections,csv,hashlib,io,json
from pathlib import Path
from discover_sources import P,NOW

INPUT=Path('C:/Users/human/Documents/카카오톡 받은 파일/six_brands_ingredients_official_detail_revised_24cols.csv')
def read(n):return json.loads((P/n).read_text(encoding='utf-8'))
def save(n,v):(P/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
master=P/'프랜차이즈_알레르기정보_데이터.csv'
with master.open(encoding='utf-8-sig',newline='') as f:
 reader=csv.DictReader(f);fields=reader.fieldnames;current=list(reader)
if not (P/'backups/before_six_brand_import.json').exists():save('backups/before_six_brand_import.json',current)
before=read('backups/before_six_brand_import.json');raw=INPUT.read_bytes();digest=hashlib.sha256(raw).hexdigest()
reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline=''));assert reader.fieldnames==fields
incoming=list(reader);assert len(incoming)==277 and all(None not in r and None not in r.values() for r in incoming)
manifest={r['brand']:r for r in read('metadata/merged_manifest.json')};brands={r['brand'] for r in incoming}
assert brands=={'역전우동','이삭토스트','미소야','홍콩반점','슬로우캘리','써브웨이'}
assert len({r['menu_id'] for r in incoming})==len(incoming)
new_exclusions={'백소정','최고당돈가스','탕화쿵푸','파스타입니다'}
assert not (brands & new_exclusions)
archive=f'sources/user_six_brands_revision_{digest[:16]}.csv';(P/archive).write_bytes(raw)
save('metadata/user_six_brand_import_source.json',[{'source_file':archive,'sha256':digest,'url':'','origin':'user_supplied_csv','original_filename':INPUT.name,'original_path':str(INPUT),'retrieved_at':NOW,'row_count':len(incoming)}])
prior_ids={r['menu_id'] for r in before};existing_affected=[r for r in before if r['brand'] in brands]
assert {r['menu_id'] for r in existing_affected}<={r['menu_id'] for r in incoming},'Revision omits an existing row: inspect before replacement'
normalized=[];original_source_pointer_valid=0
for index,original in enumerate(incoming,2):
 r=original.copy();assert r['menu_name_raw'].strip() and r['brand'] in manifest
 claimed=(P/r['source_file']).resolve()
 if r['source_sha256'] and claimed.is_relative_to(P/'sources') and claimed.is_file() and hashlib.sha256(claimed.read_bytes()).hexdigest()==r['source_sha256']:original_source_pointer_valid+=1
 original_cat=r['category'];r['category']=manifest[r['brand']]['category']
 if original_cat!=r['category'] and not r['source_subcategory']:r['source_subcategory']=original_cat
 r['source_file']=archive;r['source_sha256']=digest
 r['evidence_locator']=f'user supplied revision CSV; logical record {index}; original menu_id={original["menu_id"]}'
 r['verification_status']='user_supplied_csv_not_independently_verified'
 r['notes']+=' 사용자 제공 보완 CSV에서 병합. 공식 원문과 독립 대조는 수행하지 않았으며, 원래 검증 상태·출처 파일·위치 표기는 보관 CSV의 동일 menu_id에서 확인할 수 있음. 주요 구성 재료를 알레르기 선언 또는 전체 원재료로 해석하지 않음.'
 if original_cat!=r['category']:r['notes']+=' 원문 category는 '+original_cat+'; 통합 category는 기존 브랜드 업종 기준으로 정리.'
 if r['source_reference_date']:r['notes']+=' 기준일은 제공 CSV 기재값이며 공식 문서의 발행·개정일로 독립 확인하지 않음.'
 # Preserve supplied allergen status and blanks; never infer allergens from ingredients.
 assert r['allergens_contains_raw']==original['allergens_contains_raw']==''
 normalized.append(r)
retained=[r for r in before if r['brand'] not in brands and r['brand'] not in new_exclusions]
rows=sorted(retained+normalized,key=lambda r:(r['brand'],r['menu_name_raw']))
assert len({r['menu_id'] for r in rows})==len(rows)
assert not any('\ufffd' in v for r in rows for v in r.values())
assert {r['menu_id']:r for r in retained}=={r['menu_id']:r for r in rows if r['brand'] not in brands}
save('intermediate/user_six_brand_overlay_rows.json',normalized)
if not (P/'backups/before_six_brand_scope_exclusions.json').exists():save('backups/before_six_brand_scope_exclusions.json',read('metadata/scope_exclusions.json'))
exclusions=read('metadata/scope_exclusions.json');exclusions['excluded_brands']=list(dict.fromkeys(exclusions['excluded_brands']+sorted(new_exclusions)));exclusions['updated_at']=NOW
exclusions['six_brand_revision_decision']={'reason':'사용자가 나머지 프랜차이즈 보완 CSV를 병합하고 여기에 없는 것은 제외하라고 요청. 미확보/메뉴만 확보였던 잔여 10개 중 보완 6개를 유지하고 나머지 4개를 제외. 기존 수집 완료 브랜드는 유지.','retained_import_brands':sorted(brands),'newly_excluded':sorted(new_exclusions)}
save('metadata/scope_exclusions.json',exclusions)
policy=read('metadata/collection_scope_decisions.json');policy['updated_at']=NOW
policy['no_further_source_requests']=list(dict.fromkeys(policy['no_further_source_requests']+sorted(brands)))
policy['six_brand_import']={'source_file':archive,'sha256':digest,'accepted_brands':sorted(brands),'excluded_remaining_brands':sorted(new_exclusions),'accepted_scope':'사용자 제공 보완 CSV 범위로 수집 반영. 재료 설명·알레르기 미확인 상태 유지. 이전에 수집한 다른 브랜드는 유지.','source_authority':'사용자 제공 수정본. 원문의 공식 검증 주장을 독립 검증으로 승격하지 않음.'}
save('metadata/collection_scope_decisions.json',policy)
temp=master.with_suffix('.tmp')
with temp.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
temp.replace(master)
stats={'updated_at':NOW,'before_rows':len(before),'after_rows':len(rows),'net_added_rows':len(rows)-len(before),'batch_rows':len(normalized),'batch_by_brand':dict(collections.Counter(r['brand'] for r in normalized)),'updated_existing_rows':sum(r['menu_id'] in prior_ids for r in incoming),'new_rows':sum(r['menu_id'] not in prior_ids for r in incoming),'target_brands':len(manifest)-len(exclusions['excluded_brands']),'menu_brands':len({r['brand'] for r in rows}),'newly_excluded_brands':sorted(new_exclusions),'excluded_existing_rows_removed':sum(r['brand'] in new_exclusions for r in before),'original_source_pointer_valid_rows':original_source_pointer_valid,'allergen_declarations_added':0,'unaffected_rows_all_fields_identical':len(retained),'remaining_held_rows':len(read('intermediate/held_for_user_review.json'))}
save('metadata/user_six_brand_import_summary.json',stats);print(json.dumps(stats,ensure_ascii=False),flush=True)
