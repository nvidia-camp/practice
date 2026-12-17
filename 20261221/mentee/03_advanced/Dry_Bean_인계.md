# Dry Bean · 12/21에서 12/23으로 넘길 검토 자료

12/21의 결과는 `review_required`, `approved=false`입니다. 오프라인 매핑 검토에만 사용하세요. DB 적재, 학습, 배포 승인 여부는 별도 판단입니다.

## 다음 담당자에게 전달하기

1. 12/21 난이도 폴더의 Git Bash에서 `python dry_bean.py verify`를 실행합니다. `outputs/dry_bean/latest.json`의 `folder`에 기록된 `handoff_…` 폴더 전체를 전달하세요. 이전 실행본과 섞지 마세요.
2. `drybean/processed.csv`와 같은 폴더의 `preprocessing_manifest.json`, `quality_report.json`, 중복 후보, 개별 산출물을 그대로 유지합니다. 원천 사본, 매핑표, 다음 수업용 설정과 `handoff.json`도 함께 보냅니다.
3. 받는 사람은 원본 SHA-256과 품질 상태를 대조하세요. `handoff.json`의 `profile.origin`은 `day18_working_copy` 또는 `bundled_12_18_v4`입니다. 두 번째는 공통 원본이며, 12/18의 개인 실행 이력이 없습니다.

## 12/23에 오프라인으로 매핑하기

12/23 실습 폴더 사본에서 작업합니다. 12/21과 같은 난이도를 선택하고 기본 과제를 완성한 코드로 확인합니다. 기본 `project.json`과 `previous_results/day02`는 보존하세요. 같은 이름의 파일이 있으면 새 실습 사본에서 시작합니다.

| 전달 폴더 안의 파일 | 수신 위치 |
|---|---|
| `drybean/` 폴더 전체 | `Day04/previous_results/drybean/` 바로 아래에 `processed.csv`가 위치 |
| `project.drybean.json` | 12/23 난이도 폴더 바로 아래 |
| `data/mapping.drybean.json` | 같은 난이도의 `data/mapping.drybean.json` |
| `data/raw/own/Dry_Bean_Dataset.xlsx` | 같은 난이도의 `data/raw/own/Dry_Bean_Dataset.xlsx` |

12/23 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python 03_relational_loading/load_data.py --offline --config project.drybean.json
python 08_etl_pipeline/main.py --offline --config project.drybean.json
```

`input_audit.json`의 `counts.structured_records`가 13,611인지 확인합니다. 식별자 `sample_id`는 정수, 16개 측정값은 실수, `Class`는 문자열입니다. DB 적재·임베딩은 실행되지 않습니다. 성공한 오프라인 검사로 실제 DB 적재 성공을 주장할 수 없습니다.

## 12/28 학습 데이터의 경계

동일한 값 68쌍에 속한 136행은 검토 대상입니다. 콩의 고유 식별 정보가 없으므로 같은 개체를 두 번 측정했다고 단정할 수 없습니다. 12/21·12/23에는 13,611행을 보존합니다. 후속 검토에서 동일값이 분할 경계를 넘지 않도록 쌍마다 한 건만 남기는 정책을 정했다면, 별도 학습 사본은 13,543행입니다. 숫자 16개만 입력으로 사용하고 `Class`는 `target`으로 한 번만 둡니다. `sample_id`와 원본 행 번호는 입력에서 빼고, 표준화 통계는 훈련 데이터로만 구합니다. 12/21에는 학습 CSV를 생성하지 않습니다.

## 원천과 변경 기록

Koklu, M. & Ozkan, I. A. (2020). Dry Bean Dataset. [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset) · [DOI](https://doi.org/10.24432/C50S4B) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 측정값과 원문 열 이름 `AspectRation`을 유지하고 원본 순서대로 1부터 `sample_id`를 붙여 CSV로 변환했습니다. 출처와 변경 기록을 보존하세요. 원본 해시는 `a9efa69741c6c5d95167c962a13da23a456f7e940402a5add12639790e01f714`입니다.
