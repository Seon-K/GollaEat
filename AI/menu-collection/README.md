# 프랜차이즈 알레르기 정보 수집·정제

골라잇에서 사용한 프랜차이즈 메뉴와 알레르기 정보를 수집·정제한 코드입니다. 브랜드 공식 웹페이지와 공개 알레르기 표를 중심으로 수집했으며, 일부 항목에는 2차 출처와 제공받은 이미지·전사·보완 CSV를 사용했습니다. 출처와 확인 상태는 데이터에 함께 기록했습니다.

프로젝트에서 만든 통합 CSV는 **73개 브랜드, 6,634행, 25개 컬럼**입니다. 한 행은 출처에서 구분한 메뉴 또는 항목이며, 소스·토핑·엣지·선택 옵션도 포함됩니다. 재료 정보는 출처에서 공개한 범위까지만 기록했습니다.

## 처리 과정과 주요 파일

기존 Python 스크립트 38개와 PowerShell 스크립트 2개는 [`collected/scripts/`](collected/scripts/)에 있습니다.

| 단계 | 주요 파일 | 하는 일 |
| --- | --- | --- |
| 출처 탐색·수집 | `collect_official.py`, `discover_sources.py`, `crawl_catalogs.py`, `refresh_manifest.py` | 브랜드별 공개 페이지를 확인하고 저장 원본의 경로와 출처 URL을 기록합니다. |
| HTML·PDF·XML 추출 | `extract_master.py`, `extra_extract.py`, `extract_documents.py` | 공통 표 구조를 처리하고, 브랜드별 상세 페이지나 PDF·XML 응답에 맞는 추출 규칙을 적용합니다. |
| 이미지 표 처리 | `collect_image_tables.py`, `ocr_batch.ps1`, `ocr_image.ps1`, `extract_frank_matrix.py`, `extract_hongik_matrix.py`, `extract_mom_matrix.py`, `review_stored_images.py` | 이미지 표를 읽고 원문 대조 결과를 반영합니다. |
| 추가 자료 반영 | `build_user_batch_rows.py`, `build_user_batch2.py`~`build_user_batch5.py`, `merge_user_six_brands.py` | 추가 수집 자료, 첨부 이미지, 전사 자료와 보완 CSV를 반영합니다. |
| 통합·표준화 | `build_master.py`, `finalize_easy_collection.py`, `readability_cleanup.py` | 여러 경로에서 추출한 행을 통합하고, 확인이 필요한 항목을 분리하며, 성분명을 표준화합니다. |

## 결과 데이터 읽는 법

| 주요 컬럼 | 의미 |
| --- | --- |
| `menu_id`, `brand`, `category`, `menu_name_raw` | 항목 식별자, 브랜드, 업종, 출처의 메뉴명 |
| `source_subcategory`, `allergen_declaration_scope` | 출처의 분류와 성분 표시가 적용되는 범위 |
| `ingredients_raw`, `ingredient_scope` | 공개 재료 원문과 공개 범위 |
| `allergens_contains_raw`, `allergens_contains_normalized` | 알레르기 표시 원문과 검색·비교용 표준 성분명 |
| `components_allergens_raw`, `allergens_cross_contact_raw` | 구성품별 성분과 교차접촉 고지 |
| `sauce_info_raw`, `topping_info_raw`, `set_components_raw` | 출처가 특정 메뉴에 연결해 명시한 소스·토핑·세트 정보 |
| `source_url`, `source_reference_date`, `collected_at` | 공개 출처 주소, 자료 기준일, 수집 시각 |
| `source_file`, `source_sha256`, `evidence_locator` | 저장 원본 경로, 원본 해시, 원문에서 확인한 위치 |
| `allergen_status`, `verification_status`, `notes` | 성분 표시 상태, 자료 확인 수준, 적용 시 참고할 내용 |

예를 들어 출처에 적힌 `계란`은 원문 칸에 보존하고 표준화 칸에는 `난류`로 기록합니다. 메뉴 본체와 소스의 성분이 따로 공개되면 구성품별로 기록합니다. 성분란의 공란과 원문의 `-`는 각각 자료 미확인·미표시 등 출처의 표시 상태에 따라 해석합니다.

## 실행 환경과 입력 자료

- Python 패키지 `lxml`, `pdfplumber`, `Pillow`, `numpy`
- 이미지 OCR 작업은 Windows와 PowerShell 사용
- 웹 수집에는 공개 출처에 접근할 수 있는 네트워크 환경 필요

이 폴더는 **코드 제출용**입니다. 전체 재현에는 원본 프로젝트의 입력 자료가 필요합니다. 경로는 이 README가 있는 폴더 기준입니다.

| 단계 | 필요한 입력과 경로 |
| --- | --- |
| 출처 탐색 | `analysis/selected_80_brands.json`, `collected/metadata/brand_source_registry.json`. `collect_official.py`를 직접 실행하는 경우 `analysis/brand_candidates.json`도 필요합니다. |
| 원문 추출·통합 | `collected/metadata/merged_manifest.json`, `collected/metadata/extra_sources.json` 등 출처 기록과 각 기록이 가리키는 `collected/sources/`의 원본 |
| 이미지·추가 자료 반영 | `collected/intermediate/`의 이미지 전사·추출 결과와 추가 배치 데이터, `collected/metadata/`의 이미지 검토 결정 및 범위 기록. 일부 배치 스크립트에는 당시 첨부 이미지나 보완 CSV의 로컬 경로가 지정돼 있습니다. |

입력 자료를 준비한 작업 사본에서 `python collected/scripts/build_master.py`를 실행하면 `collected/프랜차이즈_알레르기정보_데이터.csv`를 생성하거나 갱신합니다. 실행 전에는 매니페스트의 `source_file` 값과 저장 원본 경로가 일치하는지 확인합니다.
