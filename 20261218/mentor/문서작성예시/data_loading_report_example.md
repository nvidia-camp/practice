# 데이터 적재 결과보고서 (Data Loading Report)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/data_loading_report.md`

**검수용 메모리 DB에 13,611행을 넣고 같은 입력으로 다시 실행했다. 추가된 행은 0개였다.**

| 구분 | 작성 내용 |
|---|---|
| 검수 환경 | 2026-12-16 · SQLite 메모리 DB · 검수 전용 bean_stage 테이블 |
| 입력 범위 | 공개 Dry Bean XLSX 원본 1개. 같은 원본 안에서 본문 순번 sample_id를 기본키로 사용했다. |
| 첫 실행 | 관측값 13,611행을 읽어 13,611행을 삽입했다. 실패 0행, 누락 0행이다. |
| 검증 쿼리 | `SELECT COUNT(*), COUNT(DISTINCT sample_id), COUNT(DISTINCT Class) FROM bean_stage` |
| 확인 결과 | 총 13,611행, 식별자 13,611개, 품종 7개. 식별자 순으로 읽은 전체 값이 원본과 일치했다. |
| 재실행 | 동일한 원본에 한해 `ON CONFLICT(sample_id) DO NOTHING`을 사용했다. 추가 0행, 최종 13,611행이다. |
| 최종 상태 | 연결 종료로 임시 테이블을 폐기했다. 12/23 수업용 PostgreSQL, pgvector, 임베딩은 실행하지 않았다. |

[SQLite 실측 결과](../운영/Dry_Bean/sqlite_check.json) · 같은 순번에서 원본 내용이 달라졌다면 충돌을 건너뛰기 전에 파일 해시를 확인해야 한다.

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)
