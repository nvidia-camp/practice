# AI 구현 요청 Prompt (05·06에서 사용)
다음 내용을 근거로 제공된 Vanilla JS 코드의 TODO만 완성해라. UI는 기존의 단순한 업무 창구를 유지한다. 전체 app.js 재작성, React/npm/외부 패키지, 새 API/Backend/DB/검증 변경 금지. 변경할 함수만 복사 가능한 코드로 제공하고 무엇을 하는지 주석을 짧게 남겨라.

## 실습 05 — D33-UI-01, D33-UI-02
- `requestJSON(url, method="GET", payload)`: 동일 Origin 상대 URL로 fetch. Accept application/json, payload가 있으면 Content-Type과 JSON.stringify를 사용. HTTP 비정상 상태를 확인하고 UiError로 처리. 네트워크/JSON parsing 오류 구분. 성공 응답 JSON을 반환한다. response.headers의 X-Day33-Mode=fixture이면 #mode에 FIXTURE라는 사실을 명시한다. API key·원본 traceback 노출 금지. 저장/삭제 자동 재시도 금지.
- `collectDraft()`: #draft-category 값으로 DETAIL_FIELDS[category_code]의 각 키를 찾고 #field-<key>의 공백 제거 문자열을 details에 넣는다. category_code,title,author,content,overview,details의 객체를 반환한다. 수정 revision은 호출자에서 추가하므로 이 함수에서는 추가하지 않는다.

## 실습 06 — D33-UI-03
- `askEndpoint(mode)`: mode가 rag이면 /api/v1/rag/ask, agent이면 /api/v1/agent/ask를 반환한다. 기존 fetchAgent, checkResponse, 렌더러는 변경하지 않는다. 

## 검증
상태값과 오류 표시, 이전 결과 제거, 잠금/복구, 0/false 보존. DB/Agent/Validator 검증을 변경하지 않는다. 제공된 UI를 실제 HTTP로 연동한다. 성공한 코드만 제시할 뿐 실제 유료 호출이나 DB 쓰기 실행은 하지 않는다. Fixture와 Live를 구분한다.
