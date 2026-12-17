# 데이터 라벨링 기준서 (Data Labeling Guideline)

- 문서 버전: v0.1 (수업 예시)
- 작성 시점: 이미지·문서·신호 라벨 작성 및 검수 전
- 작성 목적: 클래스 정의와 애매한 사례의 처리 규칙을 합의합니다.
- 예시 상태: 기준 설계 예시
- 대상: 동물 이미지 분류
- 권장 저장 위치: reports/data_labeling_guideline.md

| 항목 | 작성 예시 |
| --- | --- |
| Class 정의 | dog · cat · lion · bird · frog 등 지정 목록 |
| 부여 규칙 | 중심 피사체가 명확한 경우 해당 Class 1개 부여 |
| 애매한 사례 | 여러 대상이 비슷한 비중 / 식별 불가 / 중복 의심 → review_required |
| 기록 예시 | chelsea.png → cat (강의 이미지에 대한 시연 라벨, 검수 대상) |
| 검수 방법 | 원본·라벨 출처 기록, 사람이 표본 확인, 불일치 재검토 |
| 출력 | metadata/labels.csv · image_id, label, label_source, review_status |

## 비고
이미지 분류 기준 예시입니다. Bounding Box·의료영상·ECG Annotation은 각각 별도 기준이 필요합니다.
