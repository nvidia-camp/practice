# 데이터 수집 설계서 (Data Collection Design)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/data_collection_design.md`

**원본을 먼저 검증하고 인용 시트와 관측 시트를 구분한 뒤 관찰한 결과만 기록한다.**

| 구분 | 작성 내용 |
|---|---|
| 입력 | `semester_02_datasets/01_structured/excel/dry_bean/Dry_Bean_Dataset.xlsx` |
| 원천 선택 | `sample("dry_bean")`이 출처 목록에서 파일을 찾고 SHA-256을 검사한다. |
| 저장 | `copy_sample`이 작업 폴더에 원본 바이트를 복사한다. 이미 있는 사본은 해시가 일치할 때만 재사용한다. |
| 읽기 | `read_only=True`로 행을 순서대로 읽고 `Dry_Beans_Dataset`만 선택한다. 첫 행은 열 이름으로 보관한다. |
| 집계 | 16개 측정값과 Class를 한 묶음으로 세어 품종별 수량 및 동일값 후보를 기록한다. |
| 오류 대응 | 열 수나 마지막 열 이름이 다르면 실행을 중단한다. 원본의 버전과 시트 선택부터 확인한다. |
| 출력 | `02_data_exploration/outputs/inspect_…/inspection.json`의 `dry_bean` 항목 |

별도의 `--own` 옵션은 학생이 확보한 파일을 살필 때 사용한다. 이번 공통 원본은 옵션 없이 실행한다.

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)
