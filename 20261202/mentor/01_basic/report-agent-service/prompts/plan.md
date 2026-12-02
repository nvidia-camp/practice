# AI에게 전달할 계획 Prompt
기술보고서 통합 서비스의 사용자 시나리오와 API 계약을 검토해라. 현재 프로젝트는 FastAPI, PostgreSQL, pgvector, LangChain 기반이고 기존 AI Core와 Backend는 완성되어 있다. Frontend는 사용자와 Backend 사이의 창구이다. 제공된 HTML/CSS/JS 구조를 이해하고 필요 이상으로 꾸미지 않는다. 
1. 첨부할 User Scenario / User Flow / Wireframe에 맞게 필요한 메뉴와 동작을 정리한다. 
2. docs/API_CONTRACT.md 및 prompts/context.json에 맞춰 사용자 행동마다 Method/Path/Payload/Response를 매핑한다. 
3. app/static/app.js의 세 TODO 함수(requestJSON, collectDraft, askEndpoint)의 구현 계획과 실패 처리 방법을 제시한다. 
4. 허용 변경 파일은 app/static의 3개뿐이다. Backend, Validator, DB 스키마, Agent, 보호 해시, tests, 외부 패키지, .env, 실제 업무 데이터에 접근하거나 수정하지 않는다. 
5. 지금은 계획만 제시하고 실제 코드 생성은 다음 단계에 수행한다.
