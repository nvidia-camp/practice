# 검증 운영
## 전체 사용자 시나리오
신규 보고서 등록 → 인덱싱 → Direct RAG로 새 ID 검색 → Agent 복합 질의(T07) → 보고서 수정 → 기존 임베딩 검색 제외 → 재인덱싱 → 새 Revision 검색 → 삭제/연관 행 없음 확인.

1. 브라우저에서 등록한 자신의 ID를 사용한다. 인덱싱 전/후와 수정 전/후 상태를 비교한다.
2. `python -m tools.run_lab 07 --live --allow-db-write --allow-paid-llm`은 별도의 고유 임시 보고서를 사용하여 자동 통합 검증을 수행한다. 기존 원본에는 쓰기 요청을 보내지 않는다. 새 ID에서 RAG v1, T07, stale RAG, RAG v2를 검증한다. stale RAG는 근거 없음에서 LLM을 건너뛸 수 있다.
3. 결과를 `outputs/live_07_*.json`, `outputs/lab_07_live.json`에서 확인한다. 서버 로그의 단계/파일/함수/줄과 시험기의 diagnostic.phase/endpoint를 비교한다.
4. 서버 연결 실패(ConnectError)는 A의 서버 실행부터 확인. HTTP 422는 Body/Schema. agent_citation, rag_status_rule은 Prompt/출처 계약. DB_SCHEMA_MISMATCH는 기존 DDL 확인. DB_UNAVAILABLE/report_write_failed는 서버 SQLSTATE 확인. 검증을 제거하지 않는다.
5. 자기 화면에서 만든 불필요한 실습용 보고서는 확인 후 UI로 삭제한다. 자동 검증에서 생성한 보고서는 자동 정리한다. 정리 실패 시 저장된 생성 ID/cleanup_failure를 확인하고 해당 실습 데이터만 처리한다.

## 완료 조건
등록/수정/인덱싱/검색/Agent/삭제가 실제로 실행되고 DB SELECT와 일치. 기존 범위 외 count/hash 보존. 실패·미완료는 그대로 기록한다.
## 수행
1. `python -m tools.run_lab 08`로 전체 pytest를 수행한다. skipped는 통과가 아니라 미검증이다. TODO 및 UI 연동을 완성한 후 실행한다.
2. 실제 기존 7개 Agent 업무 T01~T07, 부재 ID T08, Direct RAG를 회귀 검증한다. 자동 Live 검증은 새 DB 쓰기를 수행하지 않으나 유료 LLM 호출이 여러 번 발생한다.
3. 01에서 저장한 `outputs/db_before.json`과 08의 `db_after.json`을 비교한다. 현재 실습 marker 범위 외 테이블의 row count/hash를 비교한다. 외부 동시 변경이면 실패 이유를 따로 기록한다. 기존 DB 전체가 불변이어야 한다는 의미가 아니다.
4. 실제 UI와 HTTP, DB, 모델 검증 결과를 구분하여 `reports/review.md`에 제출한다. 민감정보를 제외한 실행 결과를 정리한다.

## 완료 조건
기능 체크, 실패 원인, 변경 파일, 재현 방법, 검증 결과, 미검증 범위를 남긴다. 운영 서비스 수준의 인증·인가·HTTPS·감사·동시성 전반은 별도 설계이다.
