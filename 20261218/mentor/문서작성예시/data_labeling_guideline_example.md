# 데이터 라벨링 기준서 (Data Labeling Guideline)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/data_labeling_guideline.md`

**원천이 제공하는 Class 값을 유지하고 추측으로 품종을 새로 부여하지 않는다.**

| 구분 | 작성 내용 |
|---|---|
| 대상 | 콩 한 알의 측정 기록 하나에 품종 코드 하나를 연결한다. |
| 허용 코드 | BARBUNYA, BOMBAY, CALI, DERMASON, HOROZ, SEKER, SIRA |
| 기록 예시 | 본문 1번, Excel 2행, Area 28395, Class SEKER. 원본 정답을 그대로 채택했다. |
| 예외 | 빈 문자열이나 알려지지 않은 품종은 별도 검토 대상으로 보낸다. 면적만으로 가장 가까운 품종을 선택하지 않는다. |
| 품질 확인 | 품종별 건수의 합이 13,611행인지 확인했다. 동일한 입력에서 서로 다른 품종이 발견된 사례는 0건이다. |
| 내보내기 | 품종명은 유지하고 분류용 사본에서 열 이름만 target으로 바꾼다. |

첫 행을 0번으로 세는 모델용 배열과 1번으로 세는 본문 식별자를 구분한다.

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)
