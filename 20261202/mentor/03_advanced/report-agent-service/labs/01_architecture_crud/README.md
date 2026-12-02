# 실습 01 · Service Architecture & CRUD API
심화 / mentor 정답

6종 CRUD 및 Prompt 불변 버전, 동시 수정과 검증 경계를 확인한다.

## 개념과 파일 연결
`app/main.py` → `app/api/reports.py` → `app/services/report_service.py` → `app/db/report_repository.py` → `Database.write()` → PostgreSQL.
기존 Agent의 Repository.read()는 계속 READ ONLY이다. reports 부모와 유형별 상세 행을 한 트랜잭션에 INSERT한다. 정상 종료=commit, 예외=rollback. `revision`을 사용하여 오래된 수정 요청을 거절한다. 보고서 유형은 등록 이후 변경하지 않는다. Prompt 유형은 활성 버전을 별도 테이블에 보존한다.

## 수행
1. Swagger /docs에서 API를 확인하고 `GET /api/v1/reports/schema-check`, `GET /api/v1/reports/summary`를 호출한다.
2. `app/services/report_steps.py`의 D33-B01(common_values), D33-B02(next_revision)를 완성한다. 응용/심화는 D33-A01(page_offset), 심화는 D33-H02(next_prompt_version)도 완성한다.
3. Fixture 테스트를 먼저 실행한다. 통과 후 Live 명령으로 실제 CRUD를 수행한다. Live 명령은 baseline을 저장한 뒤 이 실행에서 만든 보고서를 등록·조회·수정·삭제한다.
4. Swagger에서 직접 연습하려면 `docs/API_CONTRACT.md`의 JSON을 복사한다. 신규 ID·Revision을 기록하고 해당 ID만 수정/삭제한다. 기존 63번은 읽기 전용이다.

## 완료 조건
201 신규 등록, 200 목록/상세/수정, stale revision 409, 삭제 200 및 상세 GET 404를 확인한다. 부모/상세/연관 데이터 검사와 기존 데이터 hash 비교를 확인한다. 기존 ID는 수정하지 않는다. Fixture 결과와 실제 HTTP 결과를 분리한다.

## 실행 명령 (프로젝트 루트)
```bash
python -m tools.run_lab 01
python -m tools.run_lab 01 --live --allow-db-write
```

## 강사용 시연 포인트
정답 함수의 주석을 사용해 입력→호출→출력의 이유를 설명한다. 자동 검증이 확인한 것과 실제 브라우저 수동 확인을 구분하고, 유료 모델/DB 실패를 성공으로 강제하지 않는다.
