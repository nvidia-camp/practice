# 실습 07 · End-to-End Integration & Debugging
기본필수 / mentor 정답

기능은 모든 난이도가 동일하다. UI는 AI 업무 창구로 단순하게 구성한다.

## 전체 사용자 시나리오
신규 보고서 등록 → 인덱싱 → Direct RAG로 새 ID 검색 → Agent 복합 질의(T07) → 보고서 수정 → 기존 임베딩 검색 제외 → 재인덱싱 → 새 Revision 검색 → 삭제/연관 행 없음 확인.

1. 브라우저에서 등록한 자신의 ID를 사용한다. 인덱싱 전/후와 수정 전/후 상태를 비교한다.
2. `python -m tools.run_lab 07 --live --allow-db-write --allow-paid-llm`은 별도의 고유 임시 보고서를 사용하여 자동 통합 검증을 수행한다. 기존 원본에는 쓰기 요청을 보내지 않는다. 새 ID에서 RAG v1, T07, stale RAG, RAG v2를 검증한다. stale RAG는 근거 없음에서 LLM을 건너뛸 수 있다.
3. 결과를 `outputs/live_07_*.json`, `outputs/lab_07_live.json`에서 확인한다. 서버 로그의 단계/파일/함수/줄과 시험기의 diagnostic.phase/endpoint를 비교한다.
4. 서버 연결 실패(ConnectError)는 A의 서버 실행부터 확인. HTTP 422는 Body/Schema. agent_citation, rag_status_rule은 Prompt/출처 계약. DB_SCHEMA_MISMATCH는 기존 DDL 확인. DB_UNAVAILABLE/report_write_failed는 서버 SQLSTATE 확인. 검증을 제거하지 않는다.
5. 자기 화면에서 만든 불필요한 실습용 보고서는 확인 후 UI로 삭제한다. 자동 검증에서 생성한 보고서는 자동 정리한다. 정리 실패 시 저장된 생성 ID/cleanup_failure를 확인하고 해당 실습 데이터만 처리한다.

## 완료 조건
등록/수정/인덱싱/검색/Agent/삭제가 실제로 실행되고 DB SELECT와 일치. 기존 범위 외 count/hash 보존. 실패·미완료는 그대로 기록한다.

## 실행 명령 (프로젝트 루트)
```bash
python -m tools.run_lab 07
python -m tools.run_lab 07 --live --allow-db-write --allow-paid-llm
```

## 강사용 시연 포인트
정답 함수의 주석을 사용해 입력→호출→출력의 이유를 설명한다. 자동 검증이 확인한 것과 실제 브라우저 수동 확인을 구분하고, 유료 모델/DB 실패를 성공으로 강제하지 않는다.
