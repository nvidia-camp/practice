# 02_intermediate · 정형 데이터 처리 · 과제 33개

## 실행 환경

Windows 11의 VS Code에서 선택한 난이도 폴더를 열고 터미널 프로필을 **Git Bash**로 선택합니다. Python 3.10~3.13 가상환경을 권장합니다. 기존 가상환경을 활성화했다면 설치 단계로 넘어가세요. 처음이라면 이 폴더에서 다음 두 줄을 실행합니다.

```bash
python -m venv .venv
source .venv/Scripts/activate
```

VS Code의 `Python: Select Interpreter`에서 같은 가상환경을 선택하세요. 다음 명령으로 위치와 패키지, 공통 데이터 15개, Word·Excel 양식을 확인합니다.

```bash
python -c "import sys; print(sys.executable)"
python -m pip install -r ../requirements.txt
python ../check_environment.py
```

설치 후 필수 실습은 오프라인으로 가능합니다. `dotenv`를 찾지 못하면 같은 터미널에서 위 설치 명령을 다시 실행하세요. `python-dotenv`가 설치됩니다. API 키와 `.env` 없이도 진행할 수 있습니다.

## 두 데이터의 역할

Iris로 1~8교시 전처리 과정을 완성합니다. 1·3·8교시에는 같은 절차를 Dry Bean에 적용해 12/23의 검토 자료를 만듭니다. 기존 `project.json`이나 Iris 결과를 교체하지 않습니다.

| 교시 | Dry Bean에서 할 일 | 확인할 결과 |
|---|---|---|
| 1 | `python dry_bean.py inspect`로 출처와 품종별 건수 확인 | 13,611행 × 17열, 품종 7개 |
| 3 | `python dry_bean.py review`로 같은 행 표시 | 후보 136행, 초과 68행, 삭제 0행 |
| 8 | `python dry_bean.py handoff` 실행 후 `python dry_bean.py verify`로 검증 | 13,611행 × 18열, `review_required`, `approved=false` |

각 행은 해당 교시의 TODO를 완료한 뒤 실행합니다. `outputs/dry_bean/latest.json`에 적힌 `handoff_…` 폴더 전체가 전달 단위입니다. 표의 `sample_id`는 추적용입니다. 학습 입력에는 16개 측정값만 들어갑니다. 12/28에 동일값 한 건씩 남기기로 검토를 마치면 별도 학습용 사본은 13,543행입니다. 12/21에는 13,611행을 보존합니다.

## 12/18 원본 선택

1교시 코드를 채운 후 아래 두 방법 중 **하나**를 사용합니다. 다른 교시의 실행 명령은 같습니다.

- **12/18에서 직접 수집한 기록을 이어갈 때**는 1교시 명령의 `python dry_bean.py inspect` 한 줄을 다음 명령으로 바꾸세요. 인수는 12/18에 실제로 실행한 **난이도 폴더**로 수정합니다. 12/21과 난이도가 달라도 됩니다.

```bash
python dry_bean.py inspect --day18 "C:/workspace/20261218_Data_Collection_v4/mentee/02_intermediate"
```

- **12/18 작업본이 없을 때**는 1교시 명령을 그대로 실행하세요. `semester_02_datasets`에 들어 있는 동일한 v4 원본을 사용합니다. 개인 실행 이력은 포함되지 않습니다.

직접 지정한 경로에서는 `data/raw/files/Dry_Bean_Dataset.xlsx`와 `01_data_exploration/outputs/` 아래의 최신 `inspection.json`을 대조합니다. 검사 기록이 없으면 12/18의 1교시를 먼저 실행하세요. 불일치하면 멈춥니다. 다른 파일로 자동 전환하지 않습니다. `profile.json`의 `origin`은 각각 `day18_working_copy`, `bundled_12_18_v4`입니다.

같은 위치를 계속 쓰려면 이 난이도 폴더에서 `cp -n .env.example .env`를 실행한 뒤 `.env`에서 필요한 줄의 맨 앞 `#`을 지우고 실제 절대 경로를 넣으세요. `DAY18_LEVEL`은 12/18 개인 난이도 폴더, `DATASETS_ROOT`는 공통 데이터 폴더 자체, `SHOW_PLOTS=1`은 그래프 창 표시용입니다. 셸 변수가 파일보다 우선하며 `--day18`이 최우선입니다. 기존 설정을 해제하려면 해당 줄을 주석 처리하고 Git Bash에서 `unset DAY18_LEVEL DATASETS_ROOT SHOW_PLOTS`를 실행합니다. 개인 `.env`는 제출하지 않습니다.

## 진행 순서

한 교시씩 진행합니다. 해당 파일의 TODO를 읽고 같은 번호의 BEGIN과 END 사이에 있는 미구현 예외 한 줄을 본인의 코드로 교체하세요.

4교시부터 중간 산출물의 해시를 확인합니다. 앞 단계를 다시 실행했다면 이후 교시도 순서대로 실행하세요. 원천이나 스키마를 바꾸면 1교시부터 재실행합니다. 각 교시의 README에 결과 파일과 문서 작성 시점이 있습니다.

### 1교시 · 원천 탐색과 자료사전

원천에서 관측 한 건이 무엇인지 정하고 데이터의 크기와 분포를 기록합니다.

```bash
python check_progress.py --through 1
python 01_data_profiling/profile_data.py --auto-dictionary
python dry_bean.py inspect
python check_submission.py --through 1
```


### 2교시 · 스키마와 품질 규칙

품질관리 계획서에 먼저 기준을 적고, 실제 표에서 열의 순서와 행별 조건을 검사합니다.

```bash
python check_progress.py --through 2
python 02_schema_quality/validate_schema.py
python check_submission.py --through 2
```


### 3교시 · 결측과 동일값 후보

실제 원천의 결측과 동일값 후보를 검토하고, 오류를 넣은 별도 사본의 격리 사유를 비교합니다.

```bash
python check_progress.py --through 3
python 03_missing_duplicate/missing_report.py
python dry_bean.py review
python check_submission.py --through 3
```


### 4교시 · 이상치 후보와 정제

Wine의 마그네슘 분포에서 이상치 처리 방법을 비교하고, 별도로 Iris를 정제합니다.

```bash
python check_progress.py --through 4
python 04_outlier_cleaning/detect_outliers.py
python check_submission.py --through 4
```


### 5교시 · 결합과 그룹별 집계

4교시 정제본에 라벨 이름을 붙이고 품종별 꽃잎 길이의 건수·평균·최솟값·최댓값을 집계합니다.

```bash
python check_progress.py --through 5
python 05_data_integration/aggregate.py
python check_submission.py --through 5
```


### 6교시 · 파생 특성과 누수 예방

5교시 결합본으로 꽃잎 넓이의 대용값과 길이 대 폭의 비율을 추가합니다.

```bash
python check_progress.py --through 6
python 06_feature_engineering/make_features.py
python check_submission.py --through 6
```


### 7교시 · 품질 판정과 근거

4교시 정제·격리·후보 표와 6교시 가공본을 대조해 품질관리 계획서의 규칙별 결과를 기록합니다.

```bash
python check_progress.py --through 7
python 07_data_validation/quality_check.py
python check_submission.py --through 7
```


### 8교시 · 통합 실행과 재현성

앞에서 완성한 함수를 같은 원천에 다시 적용합니다. 6교시 가공본과 비교한 뒤 통합 실행을 한 번 더 수행합니다.

```bash
python check_progress.py --through 8
python 08_preprocessing_pipeline/run_preprocessing.py --compare-previous
python 08_preprocessing_pipeline/verify_outputs.py --require-comparison
python 08_preprocessing_pipeline/run_preprocessing.py --compare-previous
python 08_preprocessing_pipeline/verify_outputs.py --require-comparison
python dry_bean.py handoff
python dry_bean.py verify
python check_submission.py --through 8
```

## 제출 전 확인

기본 실습을 모두 마친 후 `python -m unittest discover -s tests -v`를 실행합니다. 전처리 완료와 사용 승인은 구분합니다. 정상적인 기본 판정은 `review_required`이고 승인값은 `false`입니다. 실패가 표시되면 원인을 먼저 해결합니다. `--evidence-only`는 실패 기록만 조사하는 선택 옵션입니다.

그래프는 PNG로 저장합니다. 표시 창을 열려면 Git Bash에서 `export SHOW_PLOTS=1`을 실행합니다. 기본값은 `unset SHOW_PLOTS`로 복구합니다. `.env`에도 설정된 경우 해당 줄을 주석 처리하세요.

## 문서 작성

`reports/Dry_Bean_검토기록.md`는 1·3·8교시에 이어 씁니다. 아래 기존 9종 문서는 각각의 교시에서 지정한 데이터를 기준으로 작성합니다.

Word 6종·Excel 3종은 `reports/`에서 확인합니다. 프로그램 결과를 수기로 바꾸지 말고 실제 그래프와 수치를 양식에 옮기고 검토 근거를 적으세요. 12월 18일 수집 문서는 기존 파일을 재사용해 출처를 추적하세요.

## 직접 확보한 데이터

`자율데이터_사용안내.md` 참고. 1교시의 `--input` 탐색 옵션은 기본 프로젝트를 바꾸지 않습니다. 전체 파이프라인을 자율 데이터로 바꾸려면 project.json과 Schema를 함께 변경합니다. Iris와 다른 데이터에는 Iris의 꽃잎 수식·라벨을 강제하지 않습니다. Wine 이상치/결측/Scaling은 공통 보조 시연으로 계속 사용합니다. 18일 API 응답이 있는 경우 5교시에서 선택 변환합니다.

`check_submission.py`와 전체 단위 테스트는 기본 Iris와 Dry Bean 과제를 대상으로 합니다. 자율 데이터에서는 `check_progress.py`와 8교시의 `verify_outputs.py --require-comparison`을 사용하고 선택한 규칙에 따라 결과를 판정합니다.
