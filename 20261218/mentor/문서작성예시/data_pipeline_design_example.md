# 데이터 Pipeline 설계서 (Data Pipeline Design)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/data_pipeline_design.md`

**원본 해시와 본문 순번을 이용해 한 행이 어느 파일의 어느 관측값인지 추적한다.**

| 구분 | 작성 내용 |
|---|---|
| 입력 | 12/21 검토용 processed.csv 및 동일한 실행의 명세와 원본 XLSX |
| 추출 | 헤더와 원본 해시를 확인하고 13,611개 본문 식별자를 읽는다. |
| 변환 | sample_id는 정수, 측정값 16개는 실수, Class는 문자열로 지정한다. |
| 적재 전 확인 | 12/23의 mapped 방식으로 structured_records 13,611건을 준비한다. 품종과 수치를 원본에 대조한다. |
| 재실행 | 파일 버전과 스키마·매핑 규칙을 유지하고 같은 실행의 중복 적재 여부를 확인한다. 원본이 달라지면 별도 버전으로 관리한다. |
| 실패 대응 | 해시 불일치, 식별자 누락, 자료형 오류가 발생하면 처리 위치와 원인을 남기고 다음 단계로 전달하지 않는다. |
| 승인 상태 | 오프라인 검사에서 DB와 임베딩 실행 여부를 각각 기록한다. 운영 적재는 별도 승인 절차를 따른다. |

[12/23 오프라인 품질 결과](../운영/Dry_Bean/day23_quality.json)와 [메모리 DB 실측 예시](data_loading_report_example.md)는 실행 환경이 다르다.

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)
