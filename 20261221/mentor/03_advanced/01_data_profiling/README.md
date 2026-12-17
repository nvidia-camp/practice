# 1교시 · 원천 탐색과 자료사전

강의자료 6~13쪽　·　03_advanced

원천에서 관측 한 건이 무엇인지 정하고 데이터의 크기와 분포를 기록합니다.

**수업 진행**　개념 25분 · 구현과 확인 15분 · 문서 작성 10분을 기준으로 합니다.

## 1. 정답 코드와 설명 순서

각 파일의 해설 번호 아래에 목적, 구현 방법, 확인 기준을 단계별로 적었습니다. 표는 수강생에게 안내할 내용입니다.

| 번호 | 파일 | 수행할 작업 |
|---|---|---|
| 20261221-A-01-01 | `profile_data.py` | df의 shape에서 행과 열의 개수를 순서대로 읽으세요. 행 수를 rows, 열 수를 columns에 담아 아래 반환 사전에 연결하세요. |
| 20261221-A-01-02 | `profile_data.py` | df의 모든 셀에서 결측 여부를 판별해 전체 개수를 구하세요. 합계를 파이썬 정수 missing에 담으세요. 한 행에 두 칸이 비면 2건입니다. |
| 20261221-A-01-03 | `profile_data.py` | df의 모든 열이 같은 행을 묶고 각 묶음의 첫 행도 포함해 세세요. 같은 값이 두 번 이상 나온 묶음에 속한 전체 행 수를 정수 candidates에 담으세요. |
| 20261221-A-01-04 | `profile_data.py` | df의 수치형과 문자열 열을 모두 포함해 기초 통계를 구하세요. 원래 열 이름을 행 인덱스로, 통계 항목을 열로 배치한 표를 stats에 담으세요. |
| 20261221-A-01-05 | `profile_data.py` | df의 각 열에서 결측을 빼고 서로 다른 값이 몇 개인지 세세요. 원래 열 이름에 맞춰 stats의 unique 열에 결과를 기록하세요. |
| 20261221-A-01-06 | `visualize_profile.py` | 앞에서 유한한 숫자만 골라 둔 s로 히스토그램을 그리세요. 위쪽 축 ax1에 12개 구간의 빈도를 표시하세요. 아래쪽 상자 그림은 유지하세요. |
| 20261221-A-01-07 | `dictionary_auto.py` | 반복문에서 현재 열 c의 이름, 현재 자료형, 결측 수를 이 순서로 구하세요. 앞의 두 항목은 문자열, 결측 수는 정수로 만들어 auto 시트에 한 행씩 추가하세요. |
| 20261221-A-01-08 | `bean_profile.py` | 원본 frame에는 측정값 16열과 Class가 있습니다. 행 수 rows, 전체 결측 셀 수 missing, Class별 건수 사전 counts를 구하세요. 세 값을 rows, missing, counts 순서로 반환합니다. 행 수는 행 축에서, 결측은 두 축 전체에서 세고 품종 이름을 사전의 키로 쓰세요. |

## 2. 실행과 결과 확인

`03_advanced` 폴더에서 실행합니다. 첫 명령은 1교시까지 남은 미구현 위치와 문법 오류를 확인합니다.

```bash
python check_progress.py --through 1
python 01_data_profiling/profile_data.py --auto-dictionary
```

**대표 명령에 포함된 필수 작업**　`--auto-dictionary` 옵션과 20261221-A-01-07을 함께 사용합니다. `outputs/data_dictionary_auto.xlsx`의 자동 추출 시트를 열어 `reports/data_dictionary.xlsx`의 A~C 열과 대조하세요. 자동 사본은 직접 작성한 사전을 덮어쓰지 않습니다.

**선택 실습**　`python 01_data_profiling/profile_data.py --dataset wine --column magnesium` 또는 `--dataset excel`, `--dataset dry_bean --column Area` · 일반 파일은 `--input "C:/경로/파일.csv" --column 값열` (JSON 배열 Key는 `--records-key` 지정). 별도 exploration 폴더에 저장합니다.

**기본 실습의 확인 기준**　Iris 150행 5열, 결측 셀 0개, 동일값 후보 2행, 초과분 1행입니다.

해당 교시의 `outputs/`에서 다음 파일을 확인합니다.

`data_profile.json`, `profile_report.csv`, `figures/distribution.png` (Histogram/Box Plot), `figures/class_distribution.png`, `data_dictionary_auto.xlsx`

기본 실습에서 해당 교시까지의 Iris와 Dry Bean 결과를 점검합니다.

**Dry Bean**　17열에서 측정값 16개와 정답 `Class`를 나눕니다. `outputs/dry_bean/profile.json`의 출처·해시·품종 수를 확인하세요. 결측은 0개이고 7품종의 합은 13,611행입니다. 12/18 실습 기록을 연결하려면 아래 `inspect`에 `--day18 "실제 난이도 폴더"`를 붙입니다.

`reports/Dry_Bean_검토기록.md`의 1교시 항목을 확인합니다.

```bash
python dry_bean.py inspect
python check_submission.py --through 1
```

**수업 질문**　같은 값을 가진 두 행을 왜 모두 남기나요?

같은 개체라는 근거는 없습니다. 첫 관측까지 포함해 검토할 때는 2행, 첫 행을 기준으로 초과분을 계산할 때는 1행입니다.

### 12/18 원본 선택

1교시 코드를 채운 후 아래 두 방법 중 **하나**를 사용합니다. 다른 교시의 실행 명령은 같습니다.

- **12/18에서 직접 수집한 기록을 이어갈 때**는 1교시 명령의 `python dry_bean.py inspect` 한 줄을 다음 명령으로 바꾸세요. 인수는 12/18에 실제로 실행한 **난이도 폴더**로 수정합니다. 12/21과 난이도가 달라도 됩니다.

```bash
python dry_bean.py inspect --day18 "C:/workspace/20261218_Data_Collection_v4/mentor/03_advanced"
```

- **12/18 작업본이 없을 때**는 1교시 명령을 그대로 실행하세요. `semester_02_datasets`에 들어 있는 동일한 v4 원본을 사용합니다. 개인 실행 이력은 포함되지 않습니다.

직접 지정한 경로에서는 `data/raw/files/Dry_Bean_Dataset.xlsx`와 `01_data_exploration/outputs/` 아래의 최신 `inspection.json`을 대조합니다. 검사 기록이 없으면 12/18의 1교시를 먼저 실행하세요. 불일치하면 멈춥니다. 다른 파일로 자동 전환하지 않습니다. `profile.json`의 `origin`은 각각 `day18_working_copy`, `bundled_12_18_v4`입니다.

같은 위치를 계속 쓰려면 이 난이도 폴더에서 `cp -n .env.example .env`를 실행한 뒤 `.env`에서 필요한 줄의 맨 앞 `#`을 지우고 실제 절대 경로를 넣으세요. `DAY18_LEVEL`은 12/18 개인 난이도 폴더, `DATASETS_ROOT`는 공통 데이터 폴더 자체, `SHOW_PLOTS=1`은 그래프 창 표시용입니다. 셸 변수가 파일보다 우선하며 `--day18`이 최우선입니다. 기존 설정을 해제하려면 해당 줄을 주석 처리하고 Git Bash에서 `unset DAY18_LEVEL DATASETS_ROOT SHOW_PLOTS`를 실행합니다. 개인 `.env`는 제출하지 않습니다.

## 3. 필수 문서 작성

**Excel 직접 작성**　 `reports/data_dictionary.xlsx`의 자동 제공 열 A:C를 실제 결과와 대조하고, 의미·정의 자료형·단위·필수 여부·제약·역할·근거를 작성합니다. 6교시까지 이 파일을 이어서 수정합니다.

**Word 직접 작성**　 `reports/data_profiling_report.docx`에 실제 행/열/결측/중복 후보 및 통계량을 기록합니다. Word 삽입 > 그림으로 `01_data_profiling/outputs/figures/distribution.png`를 삽입하고 해석합니다. 독립 측정 정확성은 미검증으로 남깁니다.

강사용 `reports/`에는 작성 예시가 있습니다. 수강생은 자신의 실행 결과를 근거로 같은 이름의 양식을 완성합니다.

## 4. 완료 기준

- [ ] 해당 교시의 과제와 대표 명령 확인
- [ ] 자동 생성 파일의 실제 수치와 그래프 대조
- [ ] 문서에 판정 근거와 미확인 항목 기록
