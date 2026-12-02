# 실습 06 · RAG & Agent Result Visualization
기본필수 / mentor 정답

기능은 모든 난이도가 동일하다. UI는 AI 업무 창구로 단순하게 구성한다.

## 수행
멘티는 AI Tool로 `app.js`의 **D33-UI-03 askEndpoint**를 완성한다. `rag` → `/api/v1/rag/ask`, `agent` → `/api/v1/agent/ask`. 기존 `.text` 모델 응답 처리 및 strict Validator를 변경하지 않는다. Direct RAG 최대 300자, Agent 최대 1000자. 전체 Category는 null.

1. 실제 화면에서 Direct RAG(기존 적격 63번의 핵심 내용)와 Agent(유형별 등록 건수)를 각각 확인한다.
2. `sources`의 source_id와 본문 인용, `tool_trace.tool_call_id`와 `tool_results.tool_call_id`를 연결한다. Direct RAG는 Agent Trace가 없고 SQL 전용 결과는 sources=[]가 정상이다.
3. 0과 false, 근거 부족/미완료/HTTP 오류를 구분한다. DOM에는 textContent를 사용한다. 고정 Fixture의 경우 실제 LLM이 실행됐다고 주장하지 않는다.
4. 아래 Live 명령은 기존 데이터의 Direct RAG와 T05를 각각 실제 HTTP 호출한다. 브라우저에서 추가 질문을 실행할 때 유료 비용이 발생한다.

## 완료 조건
실제 응답의 업무 status, Sources, Trace, SQL Result 및 latency_ms가 화면에 올바르게 반영된다. 기존 모델의 비결정적 실패는 숨기지 않고 원인을 진단한다.

## 실행 명령 (프로젝트 루트)
```bash
python -m tools.run_lab 06
python -m tools.run_lab 06 --live --allow-paid-llm
```

## 강사용 시연 포인트
정답 함수의 주석을 사용해 입력→호출→출력의 이유를 설명한다. 자동 검증이 확인한 것과 실제 브라우저 수동 확인을 구분하고, 유료 모델/DB 실패를 성공으로 강제하지 않는다.
