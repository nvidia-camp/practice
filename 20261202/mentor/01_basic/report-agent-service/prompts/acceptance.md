# 완료 조건
## 수행
`app/static/index.html`은 화면, `styles.css`는 기본 배치, `app.js`는 동작이다. 이미 제공한 단순 UI shell을 활용한다. 멘티는 AI Tool을 사용하여 `app.js`의 **D33-UI-01 requestJSON**, **D33-UI-02 collectDraft** 두 함수를 완성한다. TODO/NotImplemented 자리 표시자를 제거하되 나머지 로직은 유지한다. `prompts/build.md` 참고.

1. `python -m tools.check_changes`로 보호 파일 확인.
2. server A 재시작 후 브라우저에서 보고서 목록/신규 등록/상세/수정/삭제/인덱싱 버튼을 확인한다. 쓰기는 자기 프로젝트 실습 데이터만. 페이지의 제목/유형 필터도 확인한다. **일단 작성한 보고서는 07에서 사용하고 정리해도 된다.**
3. F12 → Network: GET/POST/PUT/DELETE Method, URL, JSON Payload, HTTP Status, Response 확인. `source_id`·SQL·LLM key를 브라우저에서 생성하지 않는다.
4. 아래 자동 Live 명령은 정적 파일과 실제 목록 조회만 검사한다. 직접 화면에서 등록·수정·삭제의 성공/실패를 확인한다. `requestJSON`은 HTTP 오류와 JSON 오류·네트워크 오류를 구분하고 자동 재시도하지 않는다.

## 완료 조건
보고서 관리 화면에서 실제 저장 결과를 확인하고, 수정 시 pending/false 및 stale revision 충돌을 확인한다. 동일 Origin과 UI 표시를 직접 확인한다. 디자인 자체로 채점하지 않는다.
## 수행
멘티는 AI Tool로 `app.js`의 **D33-UI-03 askEndpoint**를 완성한다. `rag` → `/api/v1/rag/ask`, `agent` → `/api/v1/agent/ask`. 기존 `.text` 모델 응답 처리 및 strict Validator를 변경하지 않는다. Direct RAG 최대 300자, Agent 최대 1000자. 전체 Category는 null.

1. 실제 화면에서 Direct RAG(기존 적격 63번의 핵심 내용)와 Agent(유형별 등록 건수)를 각각 확인한다.
2. `sources`의 source_id와 본문 인용, `tool_trace.tool_call_id`와 `tool_results.tool_call_id`를 연결한다. Direct RAG는 Agent Trace가 없고 SQL 전용 결과는 sources=[]가 정상이다.
3. 0과 false, 근거 부족/미완료/HTTP 오류를 구분한다. DOM에는 textContent를 사용한다. 고정 Fixture의 경우 실제 LLM이 실행됐다고 주장하지 않는다.
4. 아래 Live 명령은 기존 데이터의 Direct RAG와 T05를 각각 실제 HTTP 호출한다. 브라우저에서 추가 질문을 실행할 때 유료 비용이 발생한다.

## 완료 조건
실제 응답의 업무 status, Sources, Trace, SQL Result 및 latency_ms가 화면에 올바르게 반영된다. 기존 모델의 비결정적 실패는 숨기지 않고 원인을 진단한다.
