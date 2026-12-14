# 백엔드

[GollaEat](../README.md) · [실행·배포 가이드](../docs/development.md)

식당·메뉴 카탈로그, 사용자 식이 프로필, 메뉴 판정, 사용자 활동과 관리자 API를 제공합니다. AI 챗봇도 같은 Django 프로젝트에서 카탈로그·판정 로직을 재사용합니다.

## 기술 스택

| 기술 | 역할 |
| --- | --- |
| Python 3.12 · Django 5.2 | URL 라우팅, JSON API, 세션, CSRF, ORM, 관리자 |
| SQLite | `DATABASE_URL`이 없을 때 로컬 기본 DB |
| PostgreSQL · Supabase | 배포 DB와 카탈로그·프로필 저장 |
| psycopg · dj-database-url | PostgreSQL 드라이버, 연결 풀 및 DB URL 설정 |
| python-dotenv | `BE/.env` 로딩. 기존 프로세스 환경변수 우선 |
| Gunicorn · WhiteNoise | WSGI 애플리케이션 실행과 정적 파일 제공 |
| Docker · Railway | 이미지 빌드와 배포 전 마이그레이션 |
| Django TestCase | API 계약·판정·DB·회귀 테스트 |

의존성은 [requirements.txt](requirements.txt)에 고정되어 있습니다. API는 Django의 뷰와 `JsonResponse`를 사용합니다.

## 구현 파이프라인

```mermaid
flowchart TD
    A["메뉴 식이 판정 API 요청"] --> B["URL 라우팅·세션·CSRF"]
    B --> C["입력·소유자·권한 검증"]
    C --> D["카탈로그 저장소: 매장·메뉴·옵션·출처"]
    D --> E["EvaluationContext: 규칙·성분 일괄 준비"]
    E --> F["evaluate: 식이 조건과 근거 비교"]
    F --> G{"판정 결과"}
    G --> H["match: 조건 일치"]
    G --> I["needs_check: 추가 확인 필요"]
    G --> J["mismatch: 조건 불일치"]
    H --> K["JSON: 판정·출처·미확인 항목·안내"]
    I --> K
    J --> K
```

| 단계 | 구현 |
| --- | --- |
| 요청 수신 | `config/urls.py`에서 카탈로그·식이·챗봇·관리 API로 분기 |
| 검증 | 세션 기반 프로필 소유자 식별, 요청 형식·식별자·CSRF·권한 검사 |
| 조회 | 카탈로그 저장소에서 매장·메뉴·옵션·성분·출처 조회 |
| 판정 | `EvaluationContext`가 조건·규칙·성분 조회를 재사용하고 `evaluate()`가 조건별 결과 계산 |
| 응답 | 판정 상태, 문제 성분, 미확인 항목, 출처와 사용자 안내를 JSON으로 반환 |

### 데이터 적재 및 매핑

기본 식당·메뉴를 먼저 적재한 뒤, 공식 알레르겐 자료와 AI 분석 결과를 기존 메뉴에 각각 연결합니다. 세 작업은 별도의 Django Management Command로 실행합니다.

| 명령 | 입력 및 연결 기준 | 갱신 방식 | `--dry-run` |
| --- | --- | --- | --- |
| `import_catalog` | 식당·메뉴 CSV, 선택 사항인 좌표 CSV. 식당은 `place_id`, 메뉴는 `preprocess_row_id`로 식별 | 기본키 기준 upsert. 기존 좌표를 보존하고 입력에서 빠진 기존 레코드는 유지 | 미지원 |
| `import_catalog_allergens` | 알레르겐 원본 CSV와 매장 ID·브랜드 CSV. 매장 ID로 브랜드를 확정한 뒤 정규화된 브랜드·메뉴명으로 연결 | 기존 가져오기 연결을 비활성화하고 이전 적재로 연결된 성분 선언의 검증 상태를 `unverified`(미검증)로 설정한 뒤, 이번 매칭 결과를 갱신 | 지원. 매칭 결과와 건수를 계산하며 저장은 생략 |
| `import_menu_analysis` | AI 분석 CSV. `preprocess_row_id`로 기존 메뉴를 찾고 메뉴와 매장 이름도 대조 | 메뉴별 분석 레코드를 upsert | 지원. 기존 메뉴와의 연결을 검증하고 건수를 반환 |

- **매칭 기준:** 공식 알레르겐 자료는 브랜드명과 메뉴명에 NFKC 정규화, 공백 제거, 대소문자 통일(`casefold`)을 적용합니다. 정규화된 조합에 정확히 일치하는 후보가 하나일 때만 연결합니다. 매장의 브랜드를 하나로 확정할 수 없거나 메뉴 후보가 없거나 여러 개면 건너뜁니다. 출처와 검증 요건은 연결 여부와 별도로 평가합니다.
- **데이터 무결성:** 기본 적재는 트랜잭션 안에서 처리합니다. 기존 메뉴 ID가 다른 식당에 연결되는 입력을 발견하면 식당·메뉴 변경을 함께 롤백합니다. 공식 알레르겐 자료와 AI 분석 결과는 각각 별도 레코드로 보관합니다.

### 식이 판정

판정 모듈은 `DietaryCatalog` 어댑터에 메뉴·구성품 ID를 넘겨 포함·불포함 태그, 출처, 해당하는 경우 AI 분석 정보를 받습니다. `EvaluationContext`는 여러 메뉴의 근거를 일괄 조회해 같은 요청의 평가에 재사용합니다.

- 제한 성분의 확인된 포함 근거 또는 Qwen 추출·Gemini 추정 근거가 있으면 `mismatch`로 분류합니다. AI 근거는 실제 포함 확인과 구분합니다.
- 규칙·출처·불포함 확인이 부족하면 `needs_check`로 유지합니다. AI 미언급은 불포함 근거가 아닙니다.
- 조건별 결과는 `mismatch` → `needs_check` → `match` 우선순위에 따라 종합합니다. 조건 미설정 시 `match`는 성분 안전성 확인을 뜻하지 않습니다.
- 요청 단위 일괄 조회, 프로세스 메모리 판정 캐시와 DB 파생 검색 인덱스로 반복 조회를 줄입니다. 인덱스는 설정과 DB 상태에 따라 사용합니다.

### 데이터와 관리

카탈로그 기본값은 `CATALOG_USE_DB=true`입니다. CSV는 적재 명령에서 읽으며 빈 DB는 빈 목록을 반환합니다. 세션 프로필에 식이 기준을 연결하고, 저장 메뉴·리뷰·제보는 사용자 소유권을 검사합니다. 관리 API는 Django 직원 계정과 모델별 권한을 사용하며, 제보 처리 이력을 기록합니다.

테이블 관계와 제약은 [메인 README의 DB 스키마](../README.md#db-스키마)를 참고합니다.

## 검색 및 조회 최적화

이전 메뉴 검색은 전체 메뉴와 매장 데이터를 읽고 Python에서 검색 후보를 걸러냈습니다. 현재는 ORM으로 가격·매장·분류 등 적용 가능한 조건을 DB에 전달하고, 후보 조회에는 필요한 필드만 읽습니다. DB에서 기존 정렬을 재현할 수 있는 경로는 SQL에서 정렬과 페이지 분할을 처리하고, 응답에 필요한 상세 정보는 선택된 페이지의 메뉴만 읽습니다.

위치 기반 탐색은 Haversine 직선거리로 반경을 필터링하거나 거리를 정렬합니다. 식당별 메뉴 화면이 `menu_query`를 보내면 메뉴명 **정확 일치 → 부분 일치 → 나머지** 순으로 기존 필터를 통과한 전체 후보를 정렬한 뒤 페이지를 나눕니다. `q`는 검색 후보를 좁히는 필터이며, `menu_query`는 메뉴를 제외하지 않는 정렬 기준입니다. 식이 조건 검색은 사용할 수 있는 판정 인덱스와 유효한 근거 스냅샷을 활용하며, 요건을 충족하지 않으면 기존 조회·평가 경로를 사용합니다.

기존 로컬 벤치마크에서 메뉴 검색 요청당 **DB가 반환한 행은 8,792행에서 884행으로 약 89.9% 감소**했습니다. 합성 메뉴 8,436개를 사용한 SQLite 환경에서 `23492ac`와 `5d15310`의 동일 검색 요청을 각각 30회 비교한 기록입니다. 반환 행 수는 애플리케이션이 받은 행의 합계입니다. 응답 시간과 SQL 실행 횟수는 [메인 README의 성능 표](../README.md#검색-및-조회-최적화), 별도 PostgreSQL 비교는 [카탈로그 성능 기록](catalog/API.md#final-local-measurements-2026-11-24)을 참고합니다.

## 모듈 구조

| 경로 | 담당 |
| --- | --- |
| [config/](config/) | 설정·전체 URL·상태 확인·관리 API |
| [catalog/](catalog/) | 매장·메뉴 모델, 검색·지도 조회, 적재·분석 근거 어댑터 |
| [dietary/](dietary/) | 프로필·기준·규칙·판정·주문 구성 검증·사용자 활동 |
| [chatbot/](chatbot/) | 자연어 검색과 메뉴 설명 |

## 실행과 데이터 준비

[실행·배포 가이드](../docs/development.md)의 백엔드 설치·마이그레이션 후 서버를 실행합니다. 아래 명령은 `BE/`에서 실행합니다.

```powershell
# 대상 DB와 입력 파일을 먼저 확인한 뒤 실제 카탈로그를 적재합니다.
.\.venv\Scripts\python.exe manage.py import_catalog --csv C:/data/final.csv --coordinates C:/data/coordinates.csv

# 이미 존재하는 메뉴에 AI 분석 데이터를 연결하기 전 검증합니다.
.\.venv\Scripts\python.exe manage.py import_menu_analysis --csv ../AI/menu-analysis/menugen_backend_final.csv --dry-run
```

카탈로그 CSV 경로는 예시입니다. 좌표 파일은 선택 사항이며, AI 분석 CSV만으로 기본 매장·메뉴가 생성되지는 않습니다. 마이그레이션과 데이터 적재는 별개입니다.

## 검증과 상세 문서

`BE/`에서 실행하며 운영 DB 대신 SQLite 또는 별도 테스트 DB를 사용합니다.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

[카탈로그 적재](catalog/API.md) · [카탈로그 API](catalog/API.md) · [식이 판정 계약](README.md#식이-판정) · [AI 챗봇](chatbot/README.md)
