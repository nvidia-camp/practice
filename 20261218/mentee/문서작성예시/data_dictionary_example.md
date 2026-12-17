# 데이터 사전 (Data Dictionary)

- 문서 버전: v0.1 (수업 예시)
- 작성 시점: 원천 구조 파악 직후 · 전처리 설계 전, 스키마 변경 시
- 작성 목적: 필드명·자료형·단위·값의 의미와 제약을 공유합니다.
- 예시 상태: 실제 스키마 기반 정의 예시
- 대상: Iris CSV
- 권장 저장 위치: reports/data_dictionary.md

| 항목 | 작성 예시 |
| --- | --- |
| sepal_length_cm / sepal_width_cm | float · cm · 꽃받침 길이/너비 · 양수 |
| petal_length_cm / petal_width_cm | float · cm · 꽃잎 길이/너비 · 양수 |
| target | int · 0=setosa, 1=versicolor, 2=virginica |
| sample_id (가공본) | int · 원천 행 순번 1~150 · 샘플 식별용, 실제 개체 ID 아님 |
| species (가공본) | string · target 매핑 결과 · 모델 정답 라벨 |

## 비고
원천 CSV의 첫 줄은 메타데이터이므로 측정값 행과 구분합니다.
