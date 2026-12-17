# Intermediate · 강사용

교시 폴더에서 Git Bash를 열었다면 `cd ..`로 `02_intermediate`에 먼저 이동하세요. 아래 명령은 모두 난이도 폴더 기준입니다.

번호를 검색하면 정답과 구현 이유, 주요 인자, 확인할 결과가 나옵니다. BEGIN과 END 안이 수강생이 작성할 부분입니다.

## 2교시 · 원천 탐색과 수집 계획

강의 25~37쪽 · 실습 20분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-I-02-01 | `02_data_exploration/02_data_source.py` | Iris 측정값을 표로 읽기 |
| 필수 | 20261218-I-02-02 | `02_data_exploration/02_data_source.py` | GeoJSON에서 지리 객체 목록 반환하기 |
| 필수 | 20261218-I-02-03 | `02_data_exploration/02_data_source.py` | 이미지 크기와 중앙 픽셀 기록하기 |
| 선택 | 20261218-I-02-04 | `02_data_exploration/inspect_extra.py` | Excel 시트 목록과 XML 루트 확인하기 |
| 선택 | 20261218-I-02-05 | `02_data_exploration/inspect_extra.py` | 원천별 크기와 해시를 카탈로그에 기록하기 |

### 필수 실행

위 필수 구간을 저장한 뒤 동작을 먼저 검사하세요.

```bash
python check.py 2
```

계획서와 출처 검토서를 연 뒤 수집 목적과 원천별 이용 조건을 기록합니다. Iris, 도시 지점 GeoJSON, 고양이 사진과 Dry Bean 통합 문서의 구조를 확인합니다.

```bash
python 02_data_exploration/02_data_source.py
```

**추가 원천 확인**　같은 명령이 Dry Bean도 읽습니다. `dry_bean`에서 `rows`, `feature_count`, `class_counts`의 품종 수를 확인하고 `reports/dataset_catalog.csv`의 `dry_bean` 행에 원본 출처, 작업 복사본 경로, 바이트 수, SHA-256과 중복 검토 결과를 기록하세요. `data/raw/files/Dry_Bean_Dataset.xlsx`를 12/21까지 보관합니다. `Citation_Request`는 인용 안내이므로 건수에서 제외합니다.

**강사 확인**　13,611행 × 17열 중 16열은 입력, Class는 정답입니다. HOROZ에서 같은 값이 68쌍이므로 검토 대상은 136행, 한 행씩 남길 때의 초과분은 68행입니다. 2교시에는 삭제하지 않습니다.

`02_data_exploration/outputs/inspect_*/inspection.json`에서 Iris 150행·5열, 지리 객체 58건, 사진 451×300과 3채널을 확인합니다. GeoJSON은 도시 좌표 예시입니다. 3교시 지진 관측 파일과 구별하세요. `reports/data_collection_plan.md`의 계획과 `common/config.py`의 설정이 일치해야 합니다. 공식 URL이 있는 추가 데이터 후보 1개를 조사하고 `reports/source_review.md`와 `reports/dataset_catalog.csv`에 기록하세요.

### 선택 실습과 제공 예제

```bash
python check.py 2 --extra
```

기본 실행과 별도입니다. Excel·XML·신호를 확인하려는 경우에만 실행합니다.

```bash
python 02_data_exploration/inspect_extra.py
```

`02_data_exploration/outputs/catalog_*/`의 extra_inspection.json과 catalog_evidence.csv를 비교합니다.

### 강사 확인 포인트

첫 행과 첫 측정값을 짚어 149행으로 읽히는 이유를 질문합니다. 전체 사전과 features 목록을 구별하는지 확인합니다.

[전체 순서와 제출 문서](../README.md)

## 강의 31~35쪽과 대조하기

`cities.geojson`의 첫 지점은 서울입니다. 58개 지점의 경도와 위도를 읽을 때 두 값을 뒤집지 마세요. 3교시의 지진 사건 자료와 구분합니다. [원천별 이용 범위](../../../semester_02_datasets/licenses/TEACHING.md)와 [선택 실습 방법](../../../semester_02_datasets/LOCAL_DEMOS.md)을 확인합니다.

시연할 때는 먼저 합성 자료를 표시합니다. `signal`에서 표본 인덱스를 80으로 나누는 이유는 초당 80번 기록했기 때문입니다. `sc`에서 파일 전체 해시와 픽셀 비교를 구별하세요. DICOM에는 식별자와 영상 설명이 추가되어 원시 배열과 파일 해시가 다릅니다. `video`에서는 12번 프레임과 CSV를 함께 열고 시간 0.5초와 위치를 확인합니다. OpenCV는 픽셀을 BGR 순서로 반환하며 압축 후 색이 조금 달라질 수 있습니다.

실제 패키지 예제는 선택 사항입니다. `dicom`에서는 새 UID를 만들기 때문에 반복하면 파일 해시가 달라져도 원천과 복원 픽셀은 같아야 합니다. 로컬 예제는 실습 보고서에 구조만 기록합니다. 수강생이 출력 폴더 전체를 제출하지 않도록 안내하세요.
