# 데이터 전처리 설계서 (Data Preprocessing Design)

- 문서 버전: v0.1 (수업 예시)
- 작성 시점: 전처리 코드 작성 전 · 규칙 변경 시
- 작성 목적: 원천을 어떤 규칙과 순서로 변환할지 설계합니다.
- 예시 상태: 설계 예시
- 대상: Iris 정형 데이터
- 권장 저장 위치: reports/data_preprocessing_design.md

| 항목 | 작성 예시 |
| --- | --- |
| 입력 | data/raw/files/iris.csv · 첫 줄 메타데이터 |
| 변환 순서 | skiprows=1 → 열 이름/자료형 지정 → 원천 행 순번 부여 → target을 species로 매핑 |
| 결측 / 중복 | 필수 값 결측은 분리·검토; 같은 측정값만으로 실제 개체 중복으로 판단하지 않음 |
| 이상치 | 양수·유한성 검사; 통계적 이상치는 별도 조사, 임의 삭제 금지 |
| 출력 | data/processed/iris_measurements.csv · sample_id + 측정값 4개 + species |
| 검증 | 원천 행 수와 매핑 대조; 학습용 Scaling은 데이터 분할 이후 |

## 비고
12/22에는 형식별로 문서 파싱, 이미지 Resize, 신호 Windowing 등 규칙을 별도로 추가합니다.
