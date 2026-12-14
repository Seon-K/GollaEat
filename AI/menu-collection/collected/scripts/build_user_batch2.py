"""Archive the second batch and transcribe only source-visible declarations."""
import collections,csv,hashlib,json,re
from pathlib import Path
from PIL import Image
from discover_sources import P,NOW
from extract_master import base
def read(n):return json.loads((P/n).read_text(encoding='utf-8'))
def save(n,v):(P/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
names='015e8c7b-8406-4a9c-b966-8099cc99007d edc2d685-f705-4876-a4cc-8c1a51379371 05da54cb-45f1-4577-bfd0-23b02d33ee5d 41bb9b95-c1b6-42ce-a7c9-37eb6fb441d5 52089c42-d7ae-4776-a1b8-69401b200e86 5e98a772-214f-4e77-af91-24ed695c0938 f7bbbb66-02d5-4460-8bc6-cb02861210a3 ec293559-50ad-4f7b-a3be-c92fc1efc677 8bebc002-1e1b-4f4d-b51a-e0f658d4344d aaa53598-0534-4108-99e4-4fe917affd5c'.split()
sources=[]
for i,n in enumerate(names,1):
 raw=(Path('C:/Users/human/AppData/Local/Temp')/('codex-clipboard-'+n+'.png')).read_bytes();sha=hashlib.sha256(raw).hexdigest();path='sources/user_batch2_attachment_'+str(i)+'_'+sha[:16]+'.png';(P/path).write_bytes(raw)
 sources.append({'attachment_number':i,'url':'','source_file':path,'sha256':sha,'mime':'image/png','retrieved_at':NOW,'origin':'user_attachment','pixel_size':Image.open(P/path).size})
save('intermediate/user_attachment_sources_batch2.json',sources)
raw=(P/'intermediate/user_batch2_manual.txt').read_bytes();sha=hashlib.sha256(raw).hexdigest();path='sources/user_batch2_transcription_'+sha[:16]+'.txt';(P/path).write_bytes(raw)
manual={'url':'','source_file':path,'sha256':sha,'retrieved_at':NOW}
go=next(s for s in read('intermediate/user_batch2_gopizza.json') if s.get('source_file','').endswith('0ccf6a4fe9c97e5b.jpg'))
brands={r['brand']:r for r in read('metadata/merged_manifest.json')};out=[];counts=collections.Counter()
for lineno,line in enumerate(raw.decode('utf-8').splitlines(),1):
 if not line or line.startswith('#'):continue
 if line.startswith('@'):brand,category,origin=line[1:].split('|');continue
 cells=line.split('|');name,al=cells[:2];extra=cells[2] if len(cells)>2 else '';s=manual if origin.startswith('user_') else go if origin=='go' else sources[int(origin)-1]
 for nm in name.split('·'):
  blank=al in ['[빈칸]','[표에 표시 없음]'];package='패키지 별도 표기' in al;declaration='' if blank or package else al
  a=base(brands[brand],s,nm,declaration,locator=f'batch2 {"user text" if origin.startswith("user_") else "official image" if origin=="go" else "attachment "+origin}; transcription line {lineno}')
  a['source_subcategory']=category;a['verification_status']='user_transcription_not_independently_verified' if origin.startswith('user_') else 'supplied_image_visual_checked' if origin!='go' else 'official_image_visual_checked'
  a['notes']+=' Batch2 source authority: '+('user-provided table; official original not independently compared' if origin.startswith('user_') else 'image obtained from supplied official notice URL' if origin=='go' else 'user-supplied screenshot identified with this brand')+'.'
  if origin.startswith('user_') and declaration not in ['','-']:a['allergen_status']='user_supplied_declaration'
  if blank:a['allergen_status']='source_blank';a['notes']+=' Source '+al+'; absence is not inferred.'
  if package:a['allergen_status']='unknown';a['notes']+=' Source says 해당 제품 패키지 별도 표기; package label not supplied.'
  if origin=='user_pizza':a['source_subcategory']+=' / 크러스트: '+extra;a['allergen_declaration_scope']='menu_variant';a['notes']+=' Explicit crust scope: '+extra+'. Do not apply to other crusts.'
  elif origin=='user_side':a['sauce_info_raw']=extra;a['notes']+=' Provided sauces are recorded separately without adding their allergens to the side declaration.'
  elif brand=='후라이드참잘하는집' and extra:
   a['components_allergens_raw']=extra;a['allergen_declaration_scope']='menu_with_separate_component_declarations';a['notes']+=' Sauce/seasoning statements are separate from the chicken statement; no automatic union.'
  elif extra:
   a['notes']+=' Source scope annotation: '+extra
   if '잘려' in extra:a['allergen_status']='partial_declaration'
  if brand=='반올림피자':a['source_reference_date']='2026-05';a['notes']+=' Source table has shared allergen cells across sizes. Quantities/nutrition are not being collected.'
  if brand=='투썸플레이스':a['source_reference_date']='2026-10-01';a['notes']+=' Beverage-only sheet; seasonal and branch-specific sections retained. Original dash and blank remain distinct. Size quantities were not collected.'
  if brand=='고피자':a['source_reference_date']='2026-09-07';a['notes']+=' Official notice https://gopizza.kr/promotion/detail/44 . Date is read from the image, not the older notice title. Regular/Large declarations differ for some products and remain scoped.'
  if '페닐알라닌' in declaration:a['notes']+=' Phenylalanine wording is preserved from the source column; it is not automatically mapped to a standardized food-allergen category.'
  if '엣지' in category or '토핑' in category or '도우' in category:a['allergen_declaration_scope']='component'
  out.append(a);counts[brand]+=1
save('intermediate/user_batch2_rows.json',out)
print(json.dumps({'rows':len(out),'by_brand':dict(counts)},ensure_ascii=False),flush=True)
