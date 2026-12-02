# Day33 API 계약 (실제 FastAPI OpenAPI에서도 확인)
모든 URL은 http://127.0.0.1:8000 에서 제공. 브라우저는 상대 경로를 사용한다. 기본 콘텐츠 형식 JSON. 모델 키는 서버 .env에만 둔다.

| Method | Path | 요청/결과 |
|---|---|---|
| GET | `/api/v1/reports/schema-check` | 기존 스키마 호환성 검사, write_scope marker |
| GET | `/api/v1/reports/summary` | 6종 report_count, fresh_count (LLM 없음) |
| GET | `/api/v1/reports?category_code=DAILY_WORK&keyword=RAG&page=1&page_size=20` | 목록; 선택 필터는 생략 가능, page 1부터, page_size 1~100 |
| GET | `/api/v1/reports/{id}` | 상세 + 실제 유형별 details + revision, index_status, embedding_fresh, editable |
| POST | `/api/v1/reports` | ReportDraft, 201 등록 |
| PUT | `/api/v1/reports/{id}` | ReportDraft 전체 + 현재 revision, 200 수정 |
| DELETE | `/api/v1/reports/{id}?revision=1` | 현재 revision, 200 `{"report_id":실제ID,"deleted":true}` |
| GET | `/api/v1/reports/{id}/index-status` | 현재 상세 및 상태 (LLM 없음) |
| POST | `/api/v1/reports/{id}/index` | `{"revision":1}`, 200 현재 상세. CUDA E5 passage embedding, Chat LLM 없음 |
| POST | `/api/v1/rag/ask` | RagAskRequest: question 5~300자, category_code null/6종 |
| POST | `/api/v1/agent/ask` | AskRequest: question 5~1000자, category_code null/6종 |
| GET | `/health` | 기존 DB/GPU/LLM 설정 준비 검사, 유료 호출 없음 |

## 신규 등록 Body 예시 — Swagger에서 바로 복사
아래 Body는 일일업무보고서이다. 등록 시 실제 보고서 ID가 생성되므로 응답의 ID와 revision을 사용한다. 제목 앞 marker는 서버가 추가하며 editable=true인지 확인한다. overview는 10~1000자, 제목은 UI 제목 기준 1~170자(marker 공간 확보), author 1~100자, content 1~20000자.
```json
{
  "category_code": "DAILY_WORK",
  "title": "Day33 AI 통합 검증 보고서",
  "author": "Day33 실습",
  "content": "보고서 등록과 임베딩을 분리하고 최신 Revision을 검증합니다.",
  "overview": "보고서 등록과 임베딩을 분리하고 최신 Revision의 검색 근거를 검증하는 실습입니다.",
  "details": {"work_date":"2026-12-02","progress":"API 연동 검증","blockers":""}
}
```
수정 시 위 Body에 `"revision": 1`을 추가하고 제목/본문/Overview를 수정하여 PUT 한다. 이 revision은 실제 GET 결과와 일치해야 한다. 서버는 유형 변경을 거절하며 수정 시 revision을 증가시키고 pending으로 설정한다. 기존 `report_embeddings`가 존재해도 FRESH 조건에 맞지 않으면 검색 대상이 아니다. 실제 ID는 Swagger Path에 입력한다. 예시 63번을 변경하지 않는다.

## 6종 유형별 details
모든 필드는 JSON 문자열. 선택적 빈 문자열은 blockers/quality_notes만 허용. 날짜 YYYY-MM-DD, meeting_at은 시간대 포함 ISO 8601.
| 유형 | details 필드 |
|---|---|
| EXPERIMENT | experiment_date, hypothesis, result_summary |
| DAILY_WORK | work_date, progress, blockers |
| RESEARCH_PLAN | research_goal, methodology, target_date |
| DATA_PROCESSING | dataset_name, processing_steps, quality_notes |
| PROMPT | purpose, prompt_text |
| MEETING | meeting_at, attendees, decisions |
예시 전체는 `fixtures/report_drafts.json`.
Prompt 원문 변경 시 prompt_versions 새 version_no를 추가하고 active_version_no 갱신(기존 원문 덮어쓰기 금지). 삭제는 CASCADE가 확인된 기존 스키마에서만 실행.

## HTTP vs 업무 상태
- 422 입력·유형별 필드·자료형/길이 오류. 403 실습 범위 위반/다른 Origin. 404 없음. 409 revision 충돌 또는 유형 변경. 503 DB 스키마/DB/GPU/LLM 준비 실패. 500 검증 오류. 504 LLM 시간 초과. 200 AI 응답의 `status`가 completed/insufficient_evidence/incomplete 중 어느 것인지 확인한다.
- 정상 SQL Agent 출처는 빈 배열. Direct RAG에는 tool_trace, tool_results, validation 필드 없음. 실제 Agent의 AskResponse 구조는 기존과 동일.
- 에러 응답은 code/message/details(reason,retryable) 계약 유지. 상세 원인·위치·검사 수치는 서버 로그와 `outputs/lab_XX_live.json` diagnostic으로 확인. API key·원본 보고서·전체 예외 내용을 외부로 출력하지 않는다.
