# Day34 · AI를 활용한 Frontend 구현 복습

2026-12-03 | 전원 공통 개인 실습 | 난이도 구분 없음

## 목표

이미 구현된 보고서 CRUD FastAPI를 **수정하지 않고** 두 가지 방식으로 가장 간단한 HTML·CSS·JavaScript Frontend를 완성한다. 디자인보다 실제 API 연동을 우선한다. 같은 static 폴더를 순차적으로 교체해 두 실습을 수행하고, AI에게 어떤 자료를 주어야 하는지 비교한다.

## 1. 제공 파일

```text
mentor/
├── backend/                  # 구현 완료된 CRUD API 및 저장소
│   ├── app/api/reports.py    # 방식 01에 통째로 제공할 실제 실행 스크립트
│   ├── app/main.py           # 서버 실행 및 정적 파일 제공
│   ├── app/db/              # 기존 PostgreSQL CRUD 로직 / 실습용 SQLite
│   ├── app/services/        # 검증, 쓰기 범위, 오류 계약
│   ├── requirements.txt
│   └── requirements-postgres.txt
├── static/                   # 교체할 Frontend 폴더
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── API_명세서.md              # 방식 02용 API 계약
├── Wireframe.png             # 방식 02용 간단한 화면 설계
└── README.md
```

### Backend 출처와 경계

Day33(2026-12-02) 강의 HTML `Day33_20261202_v2.html`에 내장되어 있던 보고서 CRUD 코드(`app/api/reports.py`, `app/schemas/reports.py`, `app/db/report_repository.py`, `app/db/connection.py`, `app/services/report_service.py` 등)를 토대로 CRUD 부분을 재구성했다. 원본 `D33_20261202_integrated.zip` 전체를 그대로 복제한 파일은 아니다. 6종 유형·라우트·입출력·수정 정책은 보존하고, API와 스키마를 하나의 실제 실행 파일에 배치했다. RAG/Agent/Indexing, CUDA/LLM 설정 및 이전 전체 실습은 이번 패키지 범위에서 제외했다.

**기존 PostgreSQL 사용을 우선할 수 있다.** 기존 환경을 변경하지 않고 쓰기 전 호환성을 검사한다. SQLite는 DB 접속이나 패키지 설치 문제에 대응하여 독립적인 실습을 가능하게 하는 대체 저장소이며 원본 PostgreSQL의 테이블/pgvector 구현을 대체한 것이 아니다.

## 2. 실행 준비 (Windows 11 / VS Code / Git Bash)

1. ZIP을 풀고 `mentor` 폴더를 VS Code로 열어 공통 정답을 실행한다. 수강생은 `mentee` 폴더에서 수행하며 정답을 AI에게 제공하지 않는다.
2. Terminal → New Terminal에서 Git Bash 선택. 아래 경로 확인 후 Python 가상환경을 활성화한다. 기존 수업의 venv를 이용해도 된다. 새로 만드는 경우:

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

Windows PowerShell을 쓰는 경우 `source` 대신 `.\.venv\Scripts\Activate.ps1`로 실행한다. 설치가 어려우면 기존 가상환경에서 필요한 패키지가 있는지 확인한다. VS Code Python Interpreter도 동일한 venv로 맞춘다.

### A. 기존 PostgreSQL에 연결 (기존 환경 사용 시)

- 기존 Day33과 같은 `report_agent_lab` DB 및 pgvector를 사용한다. 강사 승인 및 백업 후 실습용 가상 보고서만 작성한다. 기존 보고서 ID를 변경하지 않는다.
- `backend/.env.example`을 `backend/.env`로 복사하고 기존 `DATABASE_URL`을 그대로 설정한다. `OPENAI_API_KEY`는 필요 없다. 실제 접속 비밀번호를 AI에게 제공하지 않는다.
- 기존 서버가 8000번을 점유하고 있으면 종료하거나 아래와 같이 다른 포트를 선택한다.

```bash
python -m pip install -r requirements-postgres.txt
python -m app.main --postgres
# 8000이 이미 사용 중이면: python -m app.main --postgres --port 8001
```

브라우저에서 `/api/v1/reports/schema-check`를 먼저 열어 `mode=postgres`, `status=ready`, `database=report_agent_lab`, `vector_dimension=384`를 확인한다. 실패하면 DDL 변경, 강제 삭제 또는 자동 마이그레이션을 하지 말고 강사와 확인한다. `/docs`에서 GET 목록·상세를 점검한다. 기존 프로젝트에서 생성된 보고서도 이 복습 프로젝트의 새 scope와 다르면 조회 전용이다.

### B. 독립 실습 저장소 사용 (대체 경로)

기존 DB를 쓰지 않고 실행할 경우 아래 명령만 수행한다. `backend/outputs/reports.sqlite3`에 가상 데이터와 실제 CRUD 결과가 저장된다. 키/DB 서버/GPU가 필요 없다.

```bash
python -m app.main
# 포트 충돌 시: python -m app.main --port 8001
```

`/health`에서 `mode=sqlite`인지 확인한다. `/api/v1/reports/schema-check`는 `database=isolated SQLite (교육용)`을 반환한다. 63, 64번 가상 seed는 조회 전용이다. 다른 모드의 실제 DB 결과와 혼동하지 않는다.

공통: **브라우저에서 실제 실행 포트**를 사용한다. 서버는 실행한 터미널을 유지한다. `http://127.0.0.1:8000/docs`에서 GET `/api/v1/reports` → Try it out → Execute → HTTP 200 및 rows를 확인한다. Python 서버가 `static/`을 같은 Origin에서 제공하므로 HTML을 더블클릭하거나 Live Server를 사용하지 않는다. 서버를 다시 실행하면 SQLite 데이터는 유지된다. `outputs/write_scope_*.txt`는 쓰기 범위를 유지하므로 수정하거나 삭제하지 않는다.

### Frontend 교체 원칙

- 실행되는 Frontend는 항상 `static/index.html`, `static/styles.css`, `static/app.js`이다. URL은 `http://127.0.0.1:8000/` (자동으로 `/static/` 이동)이다.
- 두 방식 모두 같은 static 폴더를 사용한다. 방식 01을 완료한 뒤 결과를 프로젝트 외부에 복사해 보관하고, 방식 02에서 static의 세 파일만 교체한다. `backend/`, `.env`, `outputs/`는 복사하거나 교체하지 않는다.
- 전체 static 폴더를 교체하는 경우 서버 요청 중 교체하지 말고, 복사 완료 후 새로고침한다. 필요하면 서버를 종료하고 같은 명령으로 재시작한다. 파일만 수정하는 경우 서버 재시작은 일반적으로 필요 없다.
- 정답 확인은 `mentor/static/`의 세 파일을 `mentee/static/`으로 복사(덮어쓰기)하면 된다. 원래 수강생 결과는 먼저 별도로 보관한다. Backend, DB, 실행 명령, API URL은 동일하다.

## 3. 실습 01 · Backend 소스코드 기반 Frontend 구현

1. VS Code에서 `backend/app/api/reports.py`를 연다. 이 파일에 실행되는 라우터와 Pydantic 입출력 스키마가 함께 있다.
2. `Ctrl+A` → `Ctrl+C`로 파일 전체 복사. 사용하는 AI Tool에서 새 대화를 시작한다. 다른 파일·API 명세서·Wireframe은 이 방식의 AI 입력으로 제공하지 않는다.
3. 아래 예시를 참고하되 직접 Prompt를 작성하고 Python 스크립트 전체를 붙여 넣는다. 실제 업무 보고서와 .env는 입력하지 않는다.

```text
아래 Python 스크립트는 이미 구현된 FastAPI 보고서 CRUD API다.
이 파일 전체의 라우트와 입출력 스키마를 읽고 가장 간단한 Frontend를 구현해 줘.
HTML/CSS/Vanilla JS(fetch)만 사용하고 static/index.html, static/styles.css, static/app.js 세 파일의 전체 코드를 출력해. HTML의 CSS와 JS 참조는 상대 경로로 작성해.
상대 URL /api/v1/reports를 사용하고 Backend는 변경하지 마.
목록, 제목/유형 검색, 페이지 이동, 상세, 등록, 수정, 삭제, 유형별 details 입력을 구현해.
수정은 최신 revision을 쓰고 editable=false인 기존 보고서는 수정/삭제하지 못하게 해.
실제 HTTP 상태와 오류 메시지, 처리 중 버튼 상태를 확인해. Mock/로컬 저장으로 대체하지 마.
RAG, Agent, 인덱싱 기능은 추가하지 마.

[app/api/reports.py 전체 붙여넣기]
```

4. AI가 생성한 각 파일을 `static/`의 `index.html`, `styles.css`, `app.js`에 각각 통째로 저장한다. HTML에서는 `styles.css`와 `app.js`를 상대 경로로 참조해야 한다. React/Node 설치 또는 서버 추가 요구는 수락하지 않는다.
5. `http://127.0.0.1:8000/` 접속. 아래 5절의 정상 및 오류 검증 진행. 수정할 때는 해당 Frontend 파일만 수정하고 저장 후 `Ctrl+F5`로 새로고침한다.

## 4. 실습 02 · API 명세서와 Wireframe 기반 Frontend 구현

1. 방식 01에서 완성한 `static/`의 세 파일을 프로젝트 외부의 별도 보관 폴더에 복사한다. 방식 01과 독립된 AI 새 대화를 시작한다. `API_명세서.md`와 `Wireframe.png`를 업로드한다(첨부 불가 시 MD 내용을 복사하고 PNG는 이미지 입력을 지원하는 도구 사용).
2. 이 방식의 AI에는 Python Backend 코드나 방식 01 정답/결과를 제공하지 않는다. 명세와 화면 설계 정보만으로 요청한다.

```text
첨부 API_명세서.md와 Wireframe.png만 기준으로 보고서 CRUD Frontend를 구현해 줘.
HTML/CSS/Vanilla JS(fetch)만 사용하고 static/index.html, static/styles.css, static/app.js 세 파일 전체 코드를 출력해. HTML의 CSS와 JS 참조는 상대 경로로 작성해.
Wireframe의 목록·검색·상세/입력 화면을 최대한 간단히 재현해.
API 명세의 Method/URL/JSON/6종 details/오류/revision/editable 규칙을 지켜.
같은 서버의 상대 URL을 사용해 실제 CRUD를 호출하고 Backend는 변경하지 마.
명세에 없는 API, Mock 데이터, RAG/Agent/인덱싱을 추가하지 마.
```

3. AI가 생성한 파일을 같은 `static/`의 세 파일에 덮어쓴다. 방식 01 결과는 앞 단계에서 별도로 보관했으므로 비교할 수 있다. Backend와 저장소는 건드리지 않는다.
4. 같은 주소 `http://127.0.0.1:8000/`에서 `Ctrl+F5`로 새로고침한다. 방식 01과 같은 검증을 진행한다. 같은 Backend/DB를 사용하므로 방식 01에서 남겨 둔 보고서도 조회할 수 있다. 방식 01과 02의 화면을 비교하려면 보관한 파일을 다시 static에 복사한다.

## 5. 완료 확인 · 브라우저에서 반드시 실제 실행

F12 → Network → Fetch/XHR 필터 선택. 버튼을 누르고 요청 URL, Method, Payload, Status, Response를 확인한다. 아래는 각각의 Frontend에서 수행한다.

| 순서 | 수행 | 성공 기준 |
|---:|---|---|
| 1 | 최초 목록, 제목 검색, 유형 필터 | GET 200, 실제 rows/total과 화면 일치, 빈 결과 처리 |
| 2 | 기존 조회 전용 보고서 상세 | GET 200, 본문·개요·추가 필드 표시, 수정·삭제 비활성화 |
| 3 | 신규 일일업무 보고서 등록 | POST 201, 실제 ID·revision=1·editable=true, 목록 반영 |
| 4 | 등록한 보고서 상세 → 수정 | PUT 200, revision=2(현재 값+1), 변경 내용 표시 |
| 5 | 브라우저 새로고침 후 조회 | 실제 저장된 데이터가 남아 있음 |
| 6 | 신규 실습 보고서만 삭제 | DELETE 200, deleted=true, GET 재조회 404(서버 확인) |
| 7 | 오류 확인 | 빈 필수값은 UI에서 차단 또는 서버 422, 존재하지 않는 ID 404, 처리 실패 시 성공 메시지 금지 |

입력 예시: 유형 DAILY_WORK, 제목 `Day34 방식01 CRUD 테스트`, 작성자 `교육용 실습`, 본문 `신규 보고서 등록 후 수정 및 삭제를 검증합니다.`, 개요 `FastAPI와 Frontend가 실제 HTTP로 연동되는지 확인하는 교육용 보고서입니다.`, 업무일자 `2026-12-03`, 진행상황 `등록 검증`, 장애요인 빈 문자열. 방식 02에서는 제목만 구분한다.

6종 유형 중 최소 일일업무를 직접 CRUD한다. 나머지 유형의 입력 항목 전환도 확인한다. 추가 확인(전원 공통, 시간 여유 시): 자신의 등록 ID를 두 탭에서 조회한 다음 A탭 수정 → B탭의 기존 revision으로 수정 시 409와 오류 표시 확인. B탭 새로 조회 후 정상 동작한다. 이전 버전으로 자동 덮어쓰지 않는다. 스스로 생성한 보고서만 삭제한다.

## 6. 두 방법 비교

- 방식 01: 실제 스크립트에서 AI가 어떤 계약을 알아냈는가? import된 스키마나 설명이 빠지면 어떤 위험이 생기는가?
- 방식 02: API 명세와 Wireframe이 얼마나 충분했는가? Backend 담당자와 Frontend 담당자가 독립적으로 개발할 수 있는 이유는 무엇인가?
- 두 방식 모두 실제 네트워크 요청 및 결과를 검증해야 하는 이유는 무엇인가?

별도 보고서 작성은 강사 지시에 따른다. UI의 시각적 완성도보다 **실제 CRUD 동작**이 중요하다.

## 7. 오류가 발생하면

| 상황 | 확인할 것 |
|---|---|
| ModuleNotFoundError | 현재 Terminal의 venv와 `python -m pip install -r requirements.txt` 확인 |
| Port already in use | 기존 서버 종료 또는 `--port 8001`, 실제 접속 주소도 8001 |
| 빈 화면/JS 오류 | F12 Console, index.html의 CSS/JS 상대 경로, 파일 저장, Ctrl+F5 |
| 404 경로 | `/api/v1/reports` prefix, URL의 ID, 서버/포트 확인 |
| 422 | JSON 필드, 유형별 details, 날짜·길이·자료형 및 Content-Type 확인 |
| 403 | 기존 보고서 변경 금지, 동일 Origin 페이지 사용 |
| 409 | GET 상세에서 최신 revision을 다시 확인한 후 수정·삭제 |
| 503 | PostgreSQL 설정/스키마/권한 확인. 실제 DB 수정 없이 강사에게 문의하거나 독립 모드 사용 |
| CORS/Failed to fetch | HTML 직접 열기/Live Server 금지. FastAPI가 제공하는 `/` 또는 `/static/` 이용 |
| 화면은 정상인데 DB 반영 없음 | Network에서 실제 POST/PUT/DELETE 확인. localStorage/Mock 응답 금지 |

서버 종료: 터미널에서 `Ctrl+C`. 기존 PostgreSQL 데이터와 `.env`, 출력 DB 파일을 GitHub나 AI Tool에 올리지 않는다. AI에게 오류를 물을 때 민감정보를 제거한 HTTP 상태, 응답의 error.code/message, 관련 Frontend 코드만 전달한다.

---

# 강사용 참조 구현 및 검수 안내

## 정답 파일

- `static/`: 기존 두 방식 중 Wireframe 기반의 목록·상세 2열 UI를 공통 참조 정답으로 채택했다. 두 방식의 API 계약은 동일하므로 어느 방식에도 사용할 수 있다.
- 이 정답은 AI가 독립적으로 생성한 실제 실험 로그가 아니라, 동일 계약을 만족하는 강사용 참조 구현이다. 수강생의 코드는 다르게 구현될 수 있다.
- 양쪽 Backend는 수강생용과 바이트 단위로 동일하게 배포한다. 정답 확인은 API 계약과 실제 동작을 기준으로 한다.

## 해설

1. `requestJSON`은 상대 URL과 Method, Body를 실제 `fetch`로 전달하고 응답의 HTTP status를 확인한다.
2. `refreshList`는 `rows`와 `total`로 목록/페이지 상태를 그린다. DOM에 외부 입력을 넣을 때 `textContent`를 사용한다.
3. `collectDraft`는 6종 유형별 details 키를 정확히 구성한다. 등록에는 revision이 없고 수정에서만 `selected.revision`을 추가한다.
4. `renderDetail`은 실제 서버 응답을 선택 상태에 저장한다. `editable`이 false이면 변경 버튼을 사용할 수 없다.
5. `saveReport`는 POST/PUT 성공을 확인한 다음 상세를 표시하고 목록을 조회한다. 목록 갱신 실패는 저장 실패와 구분한다.
6. `deleteReport`는 현재 ID와 revision으로 DELETE하고 `deleted=true`를 확인한다. 성공 후 화면과 목록을 갱신한다.
7. 현재 PostgreSQL 모드에서는 Day33의 실제 CRUD SQL/스키마 검사 및 WriteScope 정책을 사용한다. SQLite 모드는 가상 데이터의 독립 실행 경로이다. Live PostgreSQL/pgvector는 수업 전 기존 환경에서 확인이 필요하다.

## 빠른 검증

`backend` 폴더에서 아래 테스트는 임시 디렉터리의 SQLite만 사용한다. 기존 PostgreSQL에는 접근하지 않는다. SQLite는 실제 SQL 저장소이지만 PostgreSQL Live 검증 결과는 아니다.

```bash
python -m unittest discover -s tests -v
```

실제 브라우저에서 공통 정답의 신규 보고서 등록·조회·수정·삭제 및 조회 전용 보호를 직접 확인한다. 두 방식의 학생 결과는 static 파일을 순차적으로 교체하여 비교한다. 강의용 정답을 학생에게 배포하기 전에는 mentee 패키지만 전달하고, mentor는 별도로 관리한다.
