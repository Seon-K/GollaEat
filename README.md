<p align="center">
  <img src="FE/src/assets/logo/logo_no_bg.svg" alt="골라잇 로고" width="96" />
</p>

<h1 align="center">GollaEat</h1>

<p align="center">
  <strong>내 식이 조건에 맞는 한 끼를 고르는 골라잇</strong><br />
  알레르기·채식·개인 식이 제한을 바탕으로 메뉴를 탐색하고,<br />
  재료 정보와 판단 근거를 확인해 주문 전 선택을 돕는 모바일 웹 서비스입니다.
</p>

<p align="center">
  <a href="#서비스-소개">서비스 소개</a> ·
  <a href="#주요-기능">주요 기능</a> ·
  <a href="#페이지별-화면">페이지별 화면</a> ·
  <a href="#개발-문서">상세 개발 문서</a> ·
  <a href="#팀원">팀원</a>
  <br />
  <a href="#실행-방법">실행 방법</a> ·
  <a href="#관리자-페이지-경로-및-계정">관리자 페이지</a> ·
  <a href="#기술-스택-및-전체-구성도">기술 스택 및 구성도</a> ·
  <a href="#사용한-외부-api-정보">외부 API</a> ·
  <a href="#ai-모델-정보-및-프롬프트">AI 모델 및 프롬프트</a> ·
  <a href="#데이터-출처-및-가공-범위">데이터 출처</a> ·
  <a href="#한계-및-미완성-기능">한계 및 미완성 기능</a>
</p>

## 서비스 소개

**“이 메뉴, 내 식이 조건에 맞을까?”**

골라잇은 알레르기·채식·개인 식이 제한이 있는 사람의 메뉴 선택을 돕습니다. 내 조건을 설정하고, 주변 식당의 메뉴와 재료 정보를 비교한 뒤 주문 전 확인할 내용을 살펴보세요.

## 주요 기능

| 내 조건을 설정하고                   | 먹고 싶은 메뉴를 찾고          | 근거를 확인해 주문까지        |
| :----------------------------------- | :----------------------------- | :---------------------------- |
| 알레르겐·제한 재료 설정              | 주변 식당을 목록·지도에서 탐색 | 메뉴별 판정과 판단 근거 확인  |
| 마이페이지에서 프로필·저장 메뉴 관리 | AI에게 자연어로 메뉴 질문      | 매장 문의·직원 안내·정보 제보 |

## 페이지별 화면

**식이 조건 설정 → 목록·지도 탐색 → 메뉴와 근거 확인 → 매장 확인**

<table>
  <tr>
    <th width="33%">시작</th>
    <th width="33%">식이 조건 설정</th>
    <th width="33%">식당·메뉴 탐색</th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/start.jpg" alt="골라잇 시작 화면" width="240" /></td>
    <td><img src="docs/screenshots/allergens.jpg" alt="알레르겐 선택 화면" width="240" /></td>
    <td><img src="docs/screenshots/explore.jpg" alt="식당 목록과 메뉴 탐색 화면" width="240" /></td>
  </tr>
  <tr>
    <th width="33%">지도 탐색</th>
    <th width="33%">메뉴 상세</th>
    <th width="33%">판단 근거</th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/map.jpg" alt="지도에서 주변 식당을 찾는 화면" width="240" /></td>
    <td><img src="docs/screenshots/menu.jpg" alt="메뉴 가격과 재료·알레르겐 정보 화면" width="240" /></td>
    <td><img src="docs/screenshots/reasoning.jpg" alt="식이 조건별 판단 근거 화면" width="240" /></td>
  </tr>
  <tr>
    <th width="33%">AI 메뉴 탐색</th>
    <th width="33%">직원에게 보여주기</th>
    <th width="33%">마이페이지</th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/ai.jpg" alt="자연어로 메뉴를 찾는 AI 탐색 화면" width="240" /></td>
    <td><img src="docs/screenshots/staff.jpg" alt="주문 전 직원에게 보여주는 식이 제한 안내 화면" width="240" /></td>
    <td><img src="docs/screenshots/my.jpg" alt="식이 프로필과 저장 메뉴를 관리하는 마이페이지" width="240" /></td>
  </tr>
</table>

<sub>화면의 목록과 판정은 식이 프로필·위치·등록 데이터에 따라 달라집니다. 위 메뉴 예시는 식이 조건 미설정 상태입니다.</sub>

## 메뉴 판정 안내

| 조건 일치                           | 추가 확인 필요               | 조건 불일치                                         |
| :---------------------------------- | :--------------------------- | :-------------------------------------------------- |
| 제공된 정보 기준으로 내 조건에 부합 | 정보가 부족해 매장 확인 필요 | 제한 성분의 포함 근거 또는 AI 추출·추정에 따라 제외 |

> 판정은 섭취 안전성을 보장하지 않습니다. 공식 정보와 AI 추정은 구분하며, 식이 조건 미설정 상태의 일치는 성분 확인을 뜻하지 않습니다. 실제 재료와 교차접촉 가능성은 주문 전 매장에 확인이 필요합니다.

## 개발 문서

영역별 구현과 실행·검증 방법은 아래 상세 문서에서 확인할 수 있습니다. 이 README의 통합 안내와 함께 참고부탁드립니다.

| 영역        | 상세 문서                                     | 주요 내용                                           |
| ----------- | --------------------------------------------- | --------------------------------------------------- |
| 프론트엔드  | [FE README](FE/README.md)                     | 화면 구성·라우팅·상태 관리·API 연동·검증 방법       |
| 백엔드      | [BE README](BE/README.md)                     | 모듈 구조·카탈로그·식이 판정·데이터 적재·테스트     |
| AI 챗봇     | [챗봇 README](BE/chatbot/README.md)           | 자연어 해석·대화 처리·주변 검색·모델 설정·실행 방법 |
| AI 메뉴분석 | [메뉴분석 README](AI/menu-analysis/README.md) | 수집·재료 추출·보완 추정·CSV 스키마·백엔드 연결     |
| 실행·배포   | [개발 가이드](docs/development.md)            | 로컬 실행·환경변수·Supabase 연결·Railway 배포       |

API 계약과 기능별 세부 설계는 다음 문서에 작성되어있습니다.

- [백엔드 카탈로그 API 및 데이터 적재](BE/catalog/API.md)
- [프론트엔드 API 연동 명세](FE/docs/api-spec.md)
- [지도·주변 식당 탐색 설계](FE/docs/map-discovery.md)

## 팀원

<table>
  <tr>
    <td align="center">김서연</td>
    <td align="center">황혜정</td>
    <td align="center">김서연</td>
    <td align="center">장채운</td>
    <td align="center">김상율</td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/Seon-K"><img src="https://github.com/Seon-K.png?size=160" alt="Seon-K 프로필 사진" width="80" height="80" /><br />Seon-K</a></td>
    <td align="center"><a href="https://github.com/hyejung87"><img src="https://github.com/hyejung87.png?size=160" alt="hyejung87 프로필 사진" width="80" height="80" /><br />hyejung87</a></td>
    <td align="center"><a href="https://github.com/kyeoon"><img src="https://github.com/kyeoon.png?size=160" alt="kyeoon 프로필 사진" width="80" height="80" /><br />kyeoon</a></td>
    <td align="center"><a href="https://github.com/jangchaeun660"><img src="https://github.com/jangchaeun660.png?size=160" alt="jangchaeun660 프로필 사진" width="80" height="80" /><br />jangchaeun660</a></td>
    <td align="center"><a href="https://github.com/kimyu11"><img src="https://github.com/kimyu11.png?size=160" alt="kimyu11 프로필 사진" width="80" height="80" /><br />kimyu11</a></td>
  </tr>
  <tr>
    <td align="center">팀장, 백엔드</td>
    <td align="center">백엔드</td>
    <td align="center">AI 챗봇</td>
    <td align="center">AI 메뉴분석</td>
    <td align="center">프론트엔드</td>
  </tr>
</table>

---

## 실행 방법

명령은 Windows PowerShell 기준이며 Node.js 22, Python 3.12, npm이 필요합니다. FE와 BE는 별도 터미널에서 실행합니다.

### 백엔드 설치 및 실행

```powershell
cd BE
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py runserver
```

- 백엔드: http://127.0.0.1:8000
- 상태 확인: http://127.0.0.1:8000/api/health/
- `BE/.env`는 자동 로딩되며 이미 설정된 프로세스 환경변수가 우선합니다.
- `DATABASE_URL`이 비어 있으면 로컬 SQLite, 설정돼 있으면 PostgreSQL을 사용합니다. PostgreSQL 접속 실패 시 SQLite로 자동 전환하지 않습니다.
- `migrate`는 DB 스키마와 초기 식이 기준을 준비합니다.

### 기본 데이터와 AI 분석 결과 적재

아래 명령은 `BE/`에서 실행합니다. `C:/data/final.csv`와 좌표 파일 경로는 예시이므로 실제 입력 파일로 바꿉니다. 적재 전 `.env`의 대상 DB 확인이 필요합니다.

```powershell
# 기본 식당·메뉴 적재. 좌표 파일이 없으면 --coordinates 옵션을 생략합니다.
.\.venv\Scripts\python.exe manage.py import_catalog --csv C:/data/final.csv --coordinates C:/data/coordinates.csv

# 기존 메뉴와 AI 분석 결과의 연결을 먼저 검증합니다.
.\.venv\Scripts\python.exe manage.py import_menu_analysis --csv ../AI/menu-analysis/menugen_backend_final.csv --dry-run

# 검증 후 실제 적재합니다.
.\.venv\Scripts\python.exe manage.py import_menu_analysis --csv ../AI/menu-analysis/menugen_backend_final.csv
```

Django Management Command(관리 명령)로 데이터 적재 파이프라인을 구성합니다. 입력 CSV를 검증한 뒤 식당의 `place_id`와 메뉴의 `preprocess_row_id`를 기준으로 Upsert를 수행해, 재적재 시 기존 식별자를 유지하고 같은 ID의 중복 삽입을 방지합니다. 같은 메뉴 ID가 다른 식당에 연결되면 트랜잭션을 롤백해 기존 매장·메뉴 관계를 보호합니다. AI 분석 결과는 기존 메뉴 ID와 대조한 뒤 해당 메뉴에 연결합니다. 입력 컬럼과 적재 규칙은 [카탈로그 문서](BE/catalog/API.md)를 참고합니다.

### 프론트엔드 설치 및 실행

별도 터미널에서 저장소 루트부터 시작합니다. 기존 `.env.local`이 있으면 복사를 생략합니다.

```powershell
cd FE
npm ci
Copy-Item .env.example .env.local
npm run dev
```

- 사용자 화면: http://localhost:5173
- `VITE_DATA_MODE=api`에서 실제 백엔드를 사용합니다. `mock`은 예시 데이터 확인용입니다.
- 로컬 `/api`, `/admin`, `/static` 요청은 Vite 프록시를 통해 백엔드로 전달됩니다.
- 지도는 `VITE_KAKAO_MAP_APP_KEY`와 Kakao Developers의 웹 도메인 등록이 필요합니다.
- 빌드: `npm run build`, 빌드 미리보기: `npm run preview`. 미리보기도 동일한 백엔드 프록시 설정을 사용하므로 실제 API 연동에는 BE 실행이 필요합니다.

### 관리자 페이지 경로 및 계정

| 구분                      | 로컬 접속 주소               | 용도                                              |
| ------------------------- | ---------------------------- | ------------------------------------------------- |
| 서비스 관리자 화면        | http://localhost:5173/manage | 대시보드, 식당·메뉴·식이 기준·규칙·리뷰·제보 관리 |
| Django 관리자             | http://127.0.0.1:8000/admin/ | 모델별 데이터 및 사용자·권한 관리                 |
| 프론트 경유 Django 관리자 | http://localhost:5173/admin/ | 프록시를 통한 Django 관리자 접속                  |
| 관리자 API                | `/api/manage/`               | 관리자 세션·로그인 및 리소스 처리용 JSON API      |

배포 환경에서는 프론트엔드 서비스 주소 뒤에 `/manage` 또는 `/admin/`을 붙입니다. 프론트 Caddy가 관리자 API와 Django 관리자 요청을 백엔드로 전달합니다.

관리자 계정은 `BE/`에서 생성합니다.

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

`/manage`는 **이메일과 비밀번호**로 로그인합니다. 계정 생성 시 이메일을 반드시 입력하고 다른 계정과 중복되지 않도록 합니다. Django `/admin/`은 사용자 이름과 비밀번호로 로그인합니다. 활성 상태의 직원 계정(`is_active`, `is_staff`)이 필요하며 리소스 작업에는 모델별 권한이 적용됩니다. `createsuperuser`로 만든 계정은 전체 권한을 갖습니다.

### 주요 환경변수

실제 값은 제출하지 않고 [BE/.env.example](BE/.env.example), [FE/.env.example](FE/.env.example)의 빈 항목에 각 실행 환경에서 설정합니다.

| 영역         | 환경변수                                                                   | 용도                                                                              |
| ------------ | -------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| BE           | `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`                | 실행 모드·서버 비밀키·허용 호스트. 공개 배포는 DEBUG 비활성화 및 별도 비밀키 사용 |
| BE           | `DATABASE_URL`, `SQLITE_PATH`                                              | PostgreSQL 연결 URI 또는 로컬 SQLite 경로                                         |
| BE           | `DJANGO_CSRF_TRUSTED_ORIGINS`                                              | 배포 프론트엔드 origin 허용                                                       |
| BE           | `CATALOG_USE_DB`, `CATALOG_FINAL_CSV`, `CATALOG_COORDINATE_VALIDATION_CSV` | 카탈로그 저장소와 적재 입력 경로                                                  |
| BE           | `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`                                   | 챗봇 우선 제공자와 모델                                                           |
| BE           | `GEMINI_API_KEY`, `GEMINI_MODEL`                                           | 챗봇 단독 호출 또는 대체 제공자와 모델                                            |
| BE           | `KAKAO_LOCAL_REST_API_KEY`                                                 | 챗봇 장소명 검색                                                                  |
| BE           | `CATALOG_GEOCODER`, `CATALOG_GEOCODER_API_KEY`, `CATALOG_GEOCODER_TIMEOUT` | 선택형 관리자 좌표 검색. 기본 공급자는 비활성                                     |
| FE           | `VITE_DATA_MODE`, `VITE_API_PROXY_TARGET`                                  | API/mock 선택 및 개발 백엔드 주소                                                 |
| FE           | `VITE_KAKAO_MAP_APP_KEY`                                                   | Kakao Maps JavaScript 키                                                          |
| 배포 FE      | `BACKEND_ORIGIN`                                                           | Caddy가 전달할 백엔드 origin                                                      |
| AI 분석      | `DATA_GO_KR_SERVICE_KEY`                                                   | 공공데이터 수집 인증키. 분석 폴더의 `.env` 또는 프로세스 환경변수 사용            |
| AI 분석      | `GEMINI_API_KEY`                                                           | Gemini 노트북의 보완 추정용 키                                                    |
| 이전 AI 실험 | `OPENAI_API_KEY`                                                           | OpenAI 실험 스크립트의 `--run-llm` 실행 시 필요                                   |

## 기술 스택 및 전체 구성도

| 영역      | 기술 및 역할                                                                       |
| --------- | ---------------------------------------------------------------------------------- |
| Frontend  | React 19, TypeScript, Vite, React Router, Tailwind CSS. Zustand로 식이 프로필·탐색 조건을, TanStack Query로 API 조회와 캐시를 관리 |
| Backend   | Python 3.12, Django 5.2, Django ORM·세션·CSRF·관리자, JSON API                     |
| Database  | 로컬 SQLite / 배포 Supabase PostgreSQL, psycopg                                    |
| 실시간 AI | OpenRouter·Gemini API를 통한 질문 해석과 근거 설명                                 |
| 배치 AI   | pandas·NumPy, Sentence Transformers·BGE-M3, Ollama·Qwen2.5 3B, Gemini·google-genai |
| 배포      | Docker, Railway, Caddy, Gunicorn, WhiteNoise                                       |
| 검증      | Vitest, Django TestCase, GitHub Actions, PostgreSQL 테스트 구성                    |

```mermaid
flowchart TD
    U[사용자·관리자 브라우저] --> FE[React 프론트엔드]
    FE --> P[로컬 Vite 프록시 / 배포 Caddy]
    P --> BE[Django API·세션·관리자]
    BE --> DB[(SQLite / Supabase PostgreSQL)]
    BE --> E[식이 조건·근거 판정 엔진]
    BE --> LLM[OpenRouter / Gemini]
    BE --> K[Kakao Local API]
    FE --> M[Kakao Maps JavaScript SDK]
    D[별도 준비한 식당·메뉴 CSV] --> I[import_catalog]
    I --> DB
    A[공공 음식 데이터·메뉴 텍스트] --> B[BGE-M3 매칭 → Qwen 추출 → Gemini 보완]
    B --> C[AI 분석 CSV]
    C --> J[import_menu_analysis]
    J --> DB
```

LLM은 자연어 해석과 설명을 보조합니다. 최종 메뉴 판정 상태는 서버의 식이 조건·근거 평가 로직이 결정합니다. DB 스키마는 [카탈로그 모델](BE/catalog/models.py), [식이 모델](BE/dietary/models.py)과 각 앱의 [카탈로그 마이그레이션](BE/catalog/migrations/), [식이 마이그레이션](BE/dietary/migrations/)에 정의되어 있습니다.

카탈로그 어댑터(`DietaryCatalog`)는 메뉴 ID로 성분의 포함·불포함 정보와 출처를 조회해 식이 판정 모듈에 전달합니다. 판정 모듈은 각 제한 조건을 근거와 비교하고, 여러 조건을 종합할 때 **불일치 → 추가 확인 필요 → 일치** 순으로 우선 적용합니다.

### 검색 및 조회 최적화

- **검색·위치 탐색:** Django ORM으로 식당·메뉴를 검색하고 상세 정보를 조회합니다. Haversine으로 사용자와 식당 사이의 직선거리를 계산해 반경 검색과 거리순 정렬에 사용합니다. 식당을 선택한 뒤 검색어가 있는 경우, 메뉴명 정확 일치, 부분 일치, 나머지 순으로 전체 결과를 정렬한 뒤 페이지를 나눕니다.
- **백엔드 조회:** SQL에서 검색 후보를 줄이고, 적용 가능한 필터와 정렬을 페이지 분할 전에 DB에서 처리해 해당 페이지의 상세 정보만 읽습니다. 식이 조건 검색에는 준비된 판정 인덱스를 활용하고, 인덱스를 사용할 수 없으면 기존 평가 경로로 조회합니다.
- **프론트엔드 요청:** 검색어 입력이 잠시 멈춘 뒤 요청하는 debounce를 적용하고, 검색 조건이 바뀌면 진행 중인 이전 쿼리를 취소할 수 있도록 요청에 취소 신호를 전달합니다. 조회 조건별로 결과를 캐시하고, 식이 프로필 변경 시 개인화 조회를 무효화합니다.

| 메뉴 검색 API 지표 | 개선 전 | 개선 후 | 감소율 |
| --- | ---: | ---: | ---: |
| 응답 시간 중앙값 | 약 899ms | 약 288ms | 약 68.0% |
| 요청당 SQL 실행 횟수 | 4회 | 2회 | 50% |

합성 메뉴 8,436개를 사용해 로컬 SQLite에서 동일한 검색 요청을 개선 전후 각각 30회 측정했습니다. 비교 커밋은 `23492ac`와 `5d15310`이며, 응답 시간 감소율은 표시값(899ms, 288ms) 기준입니다. 최종 배포 환경의 성능은 별도 측정이 필요합니다.

### DB 스키마

아래 ERD는 현재 모델의 주요 필드와 관계를 요약합니다. 엔터티 이름은 Django 모델명이며 실제 테이블은 기본적으로 `catalog_`, `dietary_` 접두사를 사용합니다. `PK`는 기본키, `FK`는 외래키, `UK`는 고유키입니다. Django 기본 인증·세션 테이블과 일부 부가 필드는 생략했습니다.

#### 식당·메뉴·성분 근거

```mermaid
erDiagram
    Restaurant ||--o{ Menu : offers
    Restaurant ||--o{ BusinessHours : has
    Restaurant ||--o{ Closure : has
    CatalogSource o|--o{ Restaurant : hours_source
    CatalogSource o|--o{ Closure : source
    Menu ||--o{ OptionGroup : options
    Menu ||--o{ MenuComponent : components
    OptionGroup o|--o{ MenuComponent : groups
    Menu o|--o{ FoodDeclaration : menu_target
    MenuComponent o|--o{ FoodDeclaration : component_target
    CatalogSource o|--o{ FoodDeclaration : evidence
    CatalogSource o|--o{ OptionGroup : source
    CatalogSource o|--o{ MenuComponent : source
    Menu ||--o| AllergenLink : allergen_reference
    CatalogSource ||--o{ AllergenLink : source
    AllergenLink o|--o{ FoodDeclaration : imported_from
    Menu ||--o| MenuAnalysisReference : ai_reference

    Restaurant {
        string place_id PK
        string name
        string address
        float latitude
        float longitude
        bigint hours_source_id FK
    }
    Menu {
        string preprocess_row_id PK
        string restaurant_id FK
        string name
        bigint price_amount
        string sale_status
    }
    CatalogSource {
        bigint id PK
        string title
        string url
        string source_type
        datetime checked_at
        datetime valid_until
    }
    OptionGroup {
        bigint id PK
        string menu_id FK
        string name
        int min_select
        int max_select
    }
    MenuComponent {
        uuid id PK
        string menu_id FK
        bigint group_id FK
        string name
        string role
    }
    FoodDeclaration {
        bigint id PK
        string menu_id FK
        uuid component_id FK
        bigint source_id FK
        bigint import_link_id FK
        string canonical_tag
        string presence
        string verification_status
    }
    AllergenLink {
        bigint id PK
        string menu_id FK,UK
        bigint source_id FK
        string external_menu_id
        string status
    }
    MenuAnalysisReference {
        string menu_id PK,FK
        json explicit_ingredients
        json gemini_estimated_ingredients
        string ingredient_source
        string allergy_safety_status
    }
```

이 ERD는 **식당의 메뉴와 구성품에 어떤 재료·알레르겐 정보가 연결되고, 그 정보가 어디서 왔는지** 보여줍니다.

- `FoodDeclaration`은 메뉴 전체 또는 소스·토핑 같은 구성품 하나의 재료·알레르겐 정보를 저장합니다. 각 정보가 어느 대상에 관한 것인지 명확하도록, 한 기록을 메뉴와 구성품 양쪽에 동시에 연결할 수는 없습니다.
- `MenuAnalysisReference`는 AI가 메뉴 설명에서 추출하거나 추정한 재료를 저장합니다. AI 분석 결과를 검증된 성분 정보로 오해하지 않도록 별도로 관리합니다. 성분 정보의 실제 검토 여부는 `FoodDeclaration`의 검증 상태로 구분합니다.
- `BusinessHours`는 식당의 요일별 영업시간을, `Closure`는 특정 날짜의 휴무를 저장합니다. 그림에서는 식당과의 연결만 표시했으며, 세부 필드는 원본 모델에서 확인할 수 있습니다.

#### 식이 프로필·사용자 활동·운영 관리

```mermaid
erDiagram
    Profile }o--o{ Criterion : criteria
    Criterion ||--o| SupportRule : rule
    Profile ||--o{ Favorite : saves
    Profile ||--o{ Review : writes
    Menu ||--o| MenuDietaryState : search_state
    Menu ||--o{ MenuDietaryStatus : cached_status
    Criterion ||--o{ MenuDietaryStatus : evaluates
    Restaurant o|--o{ InformationReport : restaurant_target
    Menu o|--o{ InformationReport : menu_target
    InformationReport ||--o{ ReportEvent : history
    Restaurant ||--o{ GeocodeAttempt : coordinate_search

    Profile {
        uuid id PK
        uuid guest_id UK
        boolean setup_completed
    }
    Criterion {
        bigint id PK
        string code UK
        string name
        string kind
        boolean active
    }
    SupportRule {
        bigint id PK
        bigint criterion_id FK,UK
        json excluded_tags
        boolean enabled
    }
    Favorite {
        bigint id PK
        uuid profile_id FK
        string menu_id
    }
    Review {
        bigint id PK
        uuid profile_id FK
        string menu_id
        string body
        json disclosed_conditions
    }
    MenuDietaryState {
        string menu_id PK,FK
        json evaluation_data
        bigint revision
        boolean dirty
        datetime valid_until
    }
    MenuDietaryStatus {
        bigint id PK
        string menu_id FK
        bigint criterion_id FK
        bigint menu_revision
        int rank
    }
    InformationReport {
        bigint id PK
        string restaurant_id FK
        string menu_id FK
        uuid owner_token
        string status
        json proposed_changes
    }
    ReportEvent {
        bigint id PK
        bigint report_id FK
        string action
        json before
        json after
    }
    GeocodeAttempt {
        bigint id PK
        string restaurant_id FK
        string provider
        string status
        json candidates
    }
```

`Profile.criteria`는 Django가 생성하는 중간 테이블로 연결됩니다. `Favorite.menu_id`, `Review.menu_id`는 메뉴 식별자를 저장하는 문자열이며 **DB 외래키가 아닙니다**. 제보·처리 이력·좌표 검색의 관리자 계정 참조는 그림에서 생략했습니다.

| 모델 | 역할 및 주요 제약 |
| --- | --- |
| `Restaurant`, `Menu` | 식당과 소속 메뉴. 식당은 `place_id`, 메뉴는 `preprocess_row_id`가 기본키 |
| `BusinessHours`, `Closure` | 요일별 영업시간과 날짜별 휴무. 식당별 요일·날짜 조합은 각각 고유 |
| `CatalogSource` | 정보 출처·확인일·유효기간 |
| `OptionGroup`, `MenuComponent` | 옵션 선택 개수와 소스·토핑·사이드 등 구성품 |
| `FoodDeclaration` | 재료·알레르겐의 포함/불포함/미확인 및 검증 상태. 메뉴·구성품 중 한 대상만 참조 |
| `AllergenLink` | 메뉴별 외부 알레르겐 자료 연결과 검토 상태. 메뉴당 최대 한 건 |
| `MenuAnalysisReference` | 메뉴별 Qwen 추출·Gemini 추정·공공 참고 정보. 메뉴당 최대 한 건 |
| `Profile`, `Criterion`, `SupportRule` | 세션 기반 식이 프로필, 선택 기준, 기준별 제외 태그 규칙 |
| `Favorite`, `Review` | 저장 메뉴와 리뷰. 저장 메뉴의 프로필·메뉴 ID 조합은 고유 |
| `MenuDietaryState`, `MenuDietaryStatus` | 메뉴별 파생 검색 상태와 기준별 판정 인덱스. 메뉴·기준 조합은 고유 |
| `InformationReport`, `ReportEvent` | 정보 제보와 검토·수정 전후 이력 |
| `GeocodeAttempt` | 주소·장소명 좌표 검색의 후보·적용 상태·처리 이력 |

## 사용한 외부 API 정보

| API·서비스                      | 사용 목적                                       | 설정 및 코드 위치                                                                                          |
| ------------------------------- | ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Kakao Maps JavaScript SDK       | 식당 위치와 지도 표시                           | `VITE_KAKAO_MAP_APP_KEY`, `FE/src/lib/kakaoMap.ts`                                                         |
| Kakao Local REST API            | 챗봇 장소 검색, 선택형 관리자 주소·좌표 검색    | `KAKAO_LOCAL_REST_API_KEY` / `CATALOG_GEOCODER_API_KEY`, `BE/chatbot/places.py`, `BE/catalog/geocoding.py` |
| OpenRouter Chat Completions     | 챗봇 질문 해석·설명                             | `OPENROUTER_API_KEY`, `BE/chatbot/chatbot.py`                                                              |
| Gemini GenerateContent          | 챗봇 해석·설명 및 배치 재료 보완 추정           | `GEMINI_API_KEY`, 챗봇 코드와 `AI/menu-analysis/gemini_api_test.ipynb`                                     |
| 공공데이터포털 AgriFood FdFood1 | 메뉴젠 공공 음식·재료·알레르기 참고 데이터 수집 | `DATA_GO_KR_SERVICE_KEY`, `AI/menu-analysis/collect_menugen_corrected.py`                                  |
| OpenAI Chat Completions         | 이전 재료 추출·비교 실험                        | `OPENAI_API_KEY`, `AI/menu-analysis/run_menu_ingredient_analysis.py`. 최종 분석 경로와 구분                |

## AI 모델 정보 및 프롬프트

아래 모델명은 저장소 코드·예시 설정 기준입니다. 실제 외부 제공자의 모델 가용성과 선택 결과는 실행 환경에 따라 달라질 수 있습니다.

| 역할                | 모델·설정                                                                                                            | 프롬프트·구현 위치                                                                                                     |
| ------------------- | -------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| 챗봇 우선 호출      | `OPENROUTER_MODEL=openrouter/free`. 라우팅 결과에 따라 실제 모델이 달라지며, 직접 지정 시 코드는 `:free` 모델만 허용 | `BE/chatbot/chatbot.py`의 구조화 JSON 질문 해석·제공자 호출. `BE/chatbot/explanation.py`는 DB 조회·판정 근거 설명 구성 |
| 챗봇 대체/단독 호출 | `GEMINI_MODEL=gemini-3.5-flash-lite`                                                                                 | `BE/chatbot/chatbot.py`. OpenRouter 실패 시 Gemini 키가 있으면 대체 호출                                               |
| 유사 공공 음식 매칭 | `BAAI/bge-m3`, 정규화 임베딩·코사인 유사도 상위 3개                                                                  | `AI/menu-analysis/run_bge_m3_matching.py`                                                                              |
| 메뉴 원문 재료 추출 | Ollama `qwen2.5:3b`, 최종 재개 스크립트 기준 `temperature=0`, `num_predict=400`, JSON 출력                           | `AI/menu-analysis/run_local_llm_ingredient_analysis_v5_full_resume.py`의 system/user 프롬프트                          |
| 재료 보완 추정·통합 | 노트북의 `gemini-3.5-flash-lite`                                                                                     | `AI/menu-analysis/gemini_api_test.ipynb`의 프롬프트·응답 검증·통합 셀                                                  |

배치 분석은 별도 환경이 필요합니다. 현재 통합 AI 의존성 파일은 없으며 pandas, NumPy, requests, sentence-transformers, google-genai, Jupyter, python-dotenv 등 스크립트·노트북별 의존성을 준비해야 합니다. 로컬 Qwen 실행에는 Ollama와 `qwen2.5:3b` 모델이 필요합니다.

전체 흐름은 **공공 음식 매칭 → 검토·분류 입력 준비 → Qwen 원문 추출 → Gemini 보완 추정 → 결과 통합 → 기존 메뉴에 연결**입니다. 단계별 명령은 [AI 메뉴분석 문서](AI/menu-analysis/README.md)에 있습니다.

## 데이터 출처 및 가공 범위

| 데이터                       | 출처와 처리                                                          | 포함·확인 범위                                                                                           |
| ---------------------------- | -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| 기본 식당·메뉴·좌표          | 별도 준비한 카탈로그·좌표 CSV를 `import_catalog`로 적재              | 2026-11-25 Supabase 조회 기준 식당 356곳·메뉴 8,436개. 원본 파일·수집 코드 전체·원본 URL·수집일은 현재 저장소만으로 확인할 수 없음. 제출 전 담당 자료 보완 필요 |
| 공공 음식·재료·알레르기 정보 | 공공데이터포털 AgriFood FdFood1 API를 수집하고 정규화·유사 음식 매칭 | 수집 코드 포함. 실제 매장 메뉴의 확정 재료가 아닌 참고 데이터                                            |
| 프랜차이즈 알레르겐          | 브랜드 공식 사이트·게시 자료의 CSV를 별도 적재. 정규화된 브랜드명·메뉴명이 정확히 일치하는 단일 후보만 연결(Exact Match)하며, 후보가 없거나 여러 개면 연결을 건너뜀 | 공식 호스트 목록은 `BE/catalog/franchise_sources.py`. 원문·출처·검토 상태·기준일을 함께 관리             |
| AI 메뉴 분석                 | 메뉴명·설명을 바탕으로 Qwen 추출, Gemini 추정, 공공 참고 정보 통합   | `AI/menu-analysis/menugen_backend_final.csv`: 6,034행·19컬럼. 배포 DB 적재 건수와는 별개                 |
| 사용자 입력                  | 식이 프로필·리뷰·정보 제보                                           | 실행 중 생성되는 데이터이며 운영 사용자 데이터·계정은 제출용 데이터에 포함하지 않음                      |

공공데이터 수집 코드의 요청 주소는 `https://apis.data.go.kr/1390803/AgriFood/FdFood1/getKoreanFoodFdFoodList1`입니다. 공식 프랜차이즈 출처에는 맘스터치·프랭크버거 등 브랜드 도메인이 등록돼 있으며, 도메인 등록 자체가 각 메뉴의 성분 검증 완료를 뜻하지 않습니다.

최종 AI CSV는 Qwen 명시 재료 추출 1,948건, Gemini 재료 추정 463건, 재료 정보 없음 3,623건으로 구분됩니다. Qwen 추출·Gemini 추정·공공 참고 정보는 서로 다른 근거로 보존합니다.

## 한계 및 미완성 기능

### 한계

- **재료 정보의 불완전성:** 공개된 메뉴 설명과 성분 정보를 활용하므로 실제 매장의 전체 원재료와 함량, 지점별 조리법 차이를 모두 반영하기 어렵습니다.
- **교차접촉 확인의 어려움:** 조리도구·튀김유 공동 사용 등 조리 환경에서 발생할 수 있는 알레르겐 교차접촉은 판정에 반영하지 못합니다. 주문 전 매장 확인이 필요합니다.
- **정보 갱신의 시차:** 메뉴·가격·판매 여부가 변경되어도 서비스에 즉시 반영되지 않을 수 있습니다.
- **AI 분석의 불확실성:** AI의 재료 추출·추정 결과에는 누락이나 오류가 있을 수 있습니다. 재료가 언급되지 않았다는 이유만으로 불포함을 판단할 수 없으며, 판정은 메뉴 선택을 돕는 참고 정보로 섭취 안전성을 보장하지 않습니다.
- **식이 조건 반영 범위:** 개인의 민감도와 허용량, 세부 식이 기준까지 모두 반영한 맞춤 판단에는 한계가 있습니다.
- **서비스 제공 범위:** 등록된 식당과 메뉴를 중심으로 탐색하므로 모든 지역과 매장의 정보를 포괄하지 못합니다.

### 미완성 기능 및 향후 개선

- **개인 추천 고도화:** 식이 조건뿐 아니라 선호 음식과 이용 이력을 함께 반영해 개인에게 적합한 식당과 메뉴를 추천합니다.
- **데이터 제공 범위 확대:** 더 많은 지역·식당·메뉴를 확보하고, 검증된 재료·알레르겐 정보의 제공 범위를 넓힙니다.
- **식당 전용 페이지 생성:** 식당 운영자가 매장과 메뉴, 재료·알레르겐 정보를 직접 등록·관리할 수 있는 전용 페이지를 제공합니다.
- **동행인 공동 탐색:** 동행인의 식이 조건을 함께 반영해 모두가 선택할 수 있는 식당과 메뉴를 공동으로 탐색할 수 있도록 합니다.
- **정보 변경 알림:** 저장한 식당·메뉴의 재료·알레르겐·판매 정보 등이 변경되면 사용자가 확인할 수 있도록 알림을 제공합니다.
