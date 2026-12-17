# 데이터 카탈로그 (Dataset Catalog)

- 문서 버전: v0.1 (수업 예시)
- 작성 시점: 출처 조사 때 후보 등록 · 원천 확보 후 갱신
- 작성 목적: 파일의 위치·출처·버전·이용조건과 상태를 목록으로 관리합니다.
- 예시 상태: 실제 내장 파일 검사 예시
- 대상: Iris 공개 측정 데이터
- 권장 저장 위치: reports/dataset_catalog.csv

| 항목 | 작성 예시 |
| --- | --- |
| dataset_id / format | iris / CSV |
| source_url | https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html |
| 출처 / 버전 | scikit-learn 배포본 · 정확한 패키지 버전은 별도 확인 |
| 파일 / 크기 | data/raw/files/iris.csv (저장 위치 예시) / 2734 bytes |
| SHA-256 | f13ffa8fdd56fd8e6c8d16d4081a3fbd3114bcd0aae4256c43205169cd9d1449 |
| 상태 / 비고 | 내장 파일 확인 · 최초 수집 시각 미확인 · 재배포 조건은 검토 기록 참조 |

## 비고
파일 크기와 SHA-256은 이 강의자료에 내장된 CSV에서 계산한 값입니다. 로컬 경로는 저장할 위치의 예시입니다.
