# 보고서 관리 시스템 · REST API 명세서

**Day34 공통 실습 / 2026-12-03 / CRUD 전용**

이 명세는 제공된 복습 Backend의 계약이다. Day33(12/02)의 실제 보고서 CRUD 라우트, 입력/응답 스키마, 6종 보고서 필드 및 Revision 정책을 재사용하였다. 구현 파일의 배치와 실습용 저장소 설정은 Day34에 맞게 조정하였다. 기존 읽기 전용 Agent 프로젝트의 계약과 혼동하지 않는다.

## 1. 기본 정보

| 항목 | 값 |
|---|---|
| 기본 주소 | `http://127.0.0.1:8000` (포트 변경 시 실제 서버 주소 사용) |
| API Prefix | `/api/v1/reports` |
| Frontend 주소 | `/` (자동으로 `/static/` 이동) |
| Content-Type | JSON Body 전송 시 `application/json` |
| 기술 | HTML / CSS / Vanilla JavaScript (`fetch`) |
| 호출 방식 | 상대 URL, 같은 서버 Origin. API Key 불필요 |
| 문서 | `/docs`에서 실제 OpenAPI 확인 |

서버는 이미 구현되어 있다. Frontend에서 별도 DB를 사용하거나 Mock 데이터로 응답하지 않는다. RAG·Agent·인덱싱 API는 이번 복습 범위 밖이며, 별도 구현하지 않는다.

## 2. API 목록

| Method | Path | 목적 | 요청 | 성공 응답 |
|---|---|---|---|---|
| GET | `/api/v1/reports` | 목록 조회 및 제목/유형 검색 | Query (선택) | 200 `ReportList` |
| GET | `/api/v1/reports/{report_id}` | 상세 조회 | Path의 실제 report_id | 200 `ReportDetail` |
| POST | `/api/v1/reports` | 신규 등록 | `ReportDraft` | 201 `ReportDetail` |
| PUT | `/api/v1/reports/{report_id}` | 보고서 전체 수정 | `ReportDraft` 전체 + 현재 `revision` | 200 `ReportDetail` |
| DELETE | `/api/v1/reports/{report_id}?revision=1` | 삭제 | 실제 ID 및 최신 revision | 200 `Deleted` |
| GET | `/api/v1/reports/summary` | 유형별 집계(선택 기능) | 없음 | 200 `ReportSummary` |

실습 환경 점검: `GET /health`는 현재 실행 모드 표시, `GET /api/v1/reports/schema-check`는 선택한 저장소 스키마 확인. UI에 이 점검 기능을 구현할 필요는 없다.

## 3. 목록 조회

**GET** `/api/v1/reports?category_code=DAILY_WORK&keyword=업무&page=1&page_size=20`

| Query | 자료형 | 규칙 |
|---|---|---|
| category_code | string | 6종 중 하나, 전체 조회 시 생략 |
| keyword | string | 제목 포함 검색, 최대 100자, 공백 제거 후 빈 값이면 생략 |
| page | integer | 1부터 시작, 기본 1, 최대 100000 |
| page_size | integer | 1~100, 기본 20 |

응답 예시 (가상 데이터, 실제 화면은 서버 응답을 사용):

```json
{
  "rows": [
    {"report_id":63,"title":"기존 일일업무 보고서","category_code":"DAILY_WORK","revision":1,"index_status":"pending","embedding_fresh":false,"editable":false}
  ],
  "total":1,
  "page":1,
  "page_size":20
}
```

`total`은 검색 조건에 맞는 전체 행의 수. 다음 페이지는 `page * page_size < total`일 때 가능하다. `rows` 배열을 테이블에 그린다. 제목은 HTML로 해석하지 않고 `textContent`를 사용한다. `index_status`는 `pending/ready/failed`, `embedding_fresh`는 boolean. 해당 두 값은 기존 보고서 생애주기 메타데이터이며 이번 실습에서 인덱싱을 구현하지 않는다.

## 4. 신규 등록

**POST** `/api/v1/reports`

| Body | 자료형 | 필수 및 제한 |
|---|---|---|
| category_code | string | 필수, 아래 6종 |
| title | string | 1~170자 |
| author | string | 1~100자 |
| content | string | 1~20,000자 (본문) |
| overview | string | 10~1,000자 (검색용 개요, 사용자가 작성) |
| details | object | 유형별 정확한 키를 가진 문자열 객체 |

모든 공통 필드는 필수다. 임의 필드를 추가하지 않는다. `report_id`, `revision`, `editable`, `index_status`는 등록할 때 전송하지 않는다. Body 예시:

```json
{
  "category_code":"DAILY_WORK",
  "title":"Frontend 연동 검증 보고서",
  "author":"Day34 실습",
  "content":"보고서 등록 및 조회를 확인합니다.",
  "overview":"FastAPI CRUD와 Frontend의 실제 HTTP 연동을 검증하는 실습입니다.",
  "details":{"work_date":"2026-12-03","progress":"등록과 조회 확인","blockers":""}
}
```

**201 응답 예시** (`report_id`, 제목 marker 값은 예시이며 실제 응답을 사용):

```json
{
  "report_id":65,
  "title":"[D33-0123456789ab] Frontend 연동 검증 보고서",
  "category_code":"DAILY_WORK",
  "revision":1,
  "index_status":"pending",
  "embedding_fresh":false,
  "editable":true,
  "author":"Day34 실습",
  "content":"보고서 등록 및 조회를 확인합니다.",
  "overview":"FastAPI CRUD와 Frontend의 실제 HTTP 연동을 검증하는 실습입니다.",
  "details":{"work_date":"2026-12-03","progress":"등록과 조회 확인","blockers":""},
  "active_version_no":null
}
```

서버는 현재 프로젝트에서 작성한 보고서의 제목 앞에 고유 `[D33-…] ` prefix를 붙인다. 편집 폼에서는 해당 prefix를 제거한 제목을 입력값으로 사용할 수 있다. prefix는 임의로 만들지 않는다. 실제 반환 ID·revision·editable을 저장하고 상세를 표시한 뒤 목록을 다시 조회한다.

## 5. 유형별 details

`details`의 **모든 키는 필수**이며 해당 유형의 키만 넣는다. 값은 모두 JSON 문자열(최대 20,000자, 서버에서 공백 제거)이다. `blockers`와 `quality_notes`만 빈 문자열을 허용한다. 날짜는 유효한 `YYYY-MM-DD`, `meeting_at`은 시간대가 포함된 ISO 8601 문자열이다. 예: `2026-12-03T10:00:00+09:00`.

| category_code | 표시명 | details 키 (입력 예) |
|---|---|---|
| EXPERIMENT | 실험 | `experiment_date`(2026-12-03), `hypothesis`(가설), `result_summary`(결과) |
| DAILY_WORK | 일일업무 | `work_date`(2026-12-03), `progress`(진행상황), `blockers`(장애요인 또는 빈 문자열) |
| RESEARCH_PLAN | 연구계획 | `research_goal`(목표), `methodology`(방법), `target_date`(2026-12-10) |
| DATA_PROCESSING | 데이터처리 | `dataset_name`(데이터셋명), `processing_steps`(처리 과정), `quality_notes`(품질 메모 또는 빈 문자열) |
| PROMPT | 프롬프트 | `purpose`(목적), `prompt_text`(프롬프트 원문) |
| MEETING | 회의록 | `meeting_at`(시간대 포함), `attendees`(참석자), `decisions`(결정사항) |

신규 등록 폼에서 유형 선택에 따라 추가 입력 항목을 변경한다. 수정 화면에서는 기존 category_code를 유지하며 유형 선택을 비활성화한다. PROMPT 유형은 응답에 `active_version_no` 정수가 표시되며 원문 변경 시 버전이 증가한다. 나머지는 null이다. 직접 버전을 보내지 않는다.

## 6. 상세 조회·수정·삭제

- GET `/api/v1/reports/{report_id}`: 목록의 실제 ID로 조회. 응답은 위 등록 결과와 같은 `ReportDetail`이다.
- PUT `/api/v1/reports/{report_id}`: 해당 상세의 `editable=true`일 때만 실행. 등록 Body의 여섯 필드를 모두 보내고 **현재 상세 응답의 revision**을 추가한다. 예:

```json
{
  "category_code":"DAILY_WORK",
  "title":"Frontend 연동 검증 보고서 (수정)",
  "author":"Day34 실습",
  "content":"등록, 조회, 수정의 정상 응답을 확인했습니다.",
  "overview":"실제 HTTP 요청으로 보고서 CRUD의 동작 여부를 검증했습니다.",
  "details":{"work_date":"2026-12-03","progress":"수정 완료","blockers":""},
  "revision":1
}
```

성공하면 200과 수정된 상세(예: revision=2)가 반환된다. 화면에는 서버 응답의 새 값을 표시한다. 수정 후 인덱스는 pending이 된다. 사용자가 읽던 revision과 서버 revision이 다르면 409이므로 다시 조회 후 사용자가 변경을 확인하도록 한다. 유형 변경을 시도해도 409이다. 자동으로 덮어쓰지 않는다.

- DELETE `/api/v1/reports/{report_id}?revision=2`: 확인 대화상자 후 현재 선택 보고서의 실제 revision을 Query에 넣는다. Body 없음. 성공 응답 `{"report_id":65,"deleted":true}`. 목록을 새로 요청하고 상세를 닫는다. 삭제된 ID를 GET하면 404.
- `editable=false`인 기존 보고서는 수정 및 삭제 버튼을 비활성화한다. UI 제어와 별개로 Backend도 실제 쓰기 제한을 적용한다. 기존 보고서(예: 63번)를 수정·삭제하지 않는다.

## 7. 오류 규격

```json
{"error":{"code":"REPORT_CONFLICT","message":"보고서 Revision 또는 유형이 변경되었습니다. 다시 조회하세요.","details":{"reason":"revision_conflict","retryable":false}}}
```

| HTTP 상태 | 의미 | UI 동작 |
|---|---|---|
| 422 | 필수 입력, 길이, 타입, 날짜 또는 details 불일치 | 에러 표시, 입력 수정 |
| 403 | 기존 보고서 변경 또는 다른 Origin 쓰기 요청 | 변경 금지, 오류 표시 |
| 404 | 존재하지 않는 ID | 상세 갱신/닫기 |
| 409 | revision 충돌 또는 유형 변경 | 새로 조회하고 수정 내용 확인 |
| 503 | DB/스키마/설정 문제 | 서버 점검, 재등록 자동 실행 금지 |
| 500 | 내부/응답 계약 오류 | 실패 표시, 서버 로그 확인 |

`response.ok`로 성공 여부를 구분하고 `error.message`를 사용자에게 보여준다. 처리 중 버튼을 비활성화하고 종료 후 복구한다. 저장은 성공했지만 목록 새로고침만 실패한 경우 두 결과를 구분한다. 외부 HTML 삽입과 실제 키·민감한 보고서 전송을 하지 않는다.

## 8. 선택 집계 API

`GET /api/v1/reports/summary`의 응답은 `{"rows":[{"category_code":"DAILY_WORK","report_count":1,"fresh_count":0}, ...]}`이다. 모든 6종이 반환된다. 집계 UI는 선택 사항이며 Wireframe에 반드시 넣을 필요는 없다.

## 9. 구현 및 검증 범위

- 세 파일 `index.html`, `styles.css`, `app.js`만 작성한다. HTML에서 CSS와 JS는 상대 경로로 로드한다.
- 동일한 FastAPI 서버의 상대 URL을 사용한다. `file://`로 직접 열거나 별도 Live Server를 띄우지 않는다.
- 목록, 상세, 등록, 수정, 삭제, 제목/유형 검색, 페이지 이동, 오류, 조회 전용 제어가 완료 기준이다.
- 가상 응답의 ID를 하드코딩하지 않는다. DB에 들어가는 입력은 가상 보고서만 사용한다.
- 화면 새로고침 뒤에도 실제 저장 결과가 유지되어야 한다. `localStorage`는 서버 DB를 대체하지 않는다.
