# 4교시 · 이상치 후보와 정제

강의자료 32~39쪽　·　03_advanced

Wine의 마그네슘 분포에서 이상치 처리 방법을 비교하고, 별도로 Iris를 정제합니다.

**수업 진행**　개념 25분 · 구현과 확인 17분 · 문서 작성 8분을 기준으로 합니다.

## 1. 정답 코드와 설명 순서

각 파일의 해설 번호 아래에 목적, 구현 방법, 확인 기준을 단계별로 적었습니다. 표는 수강생에게 안내할 내용입니다.

| 번호 | 파일 | 수행할 작업 |
|---|---|---|
| 20261221-A-04-01 | `detect_outliers.py` | 수치열 s에서 누적 비율 25%와 75%에 해당하는 값을 순서대로 구하세요. 작은 쪽을 q1, 큰 쪽을 q3에 담아 아래 경계 계산에 사용하세요. |
| 20261221-A-04-02 | `detect_outliers.py` | 위에서 구한 두 사분위수로 중앙 50% 구간의 폭을 구하세요. 상위 사분위수에서 하위 사분위수를 뺀 값을 iqr에 담으세요. |
| 20261221-A-04-03 | `detect_outliers.py` | s에서 lower 미만이거나 upper 초과인 값만 후보로 표시하세요. 행별 불리언 결과를 mask에 담으세요. 경계와 같은 값은 후보에서 제외하세요. |
| 20261221-A-04-04 | `detect_outliers.py` | s의 각 값이 평균에서 얼마나 떨어져 있는지를 앞에서 검사한 모집단 표준편차 std 단위로 나타내세요. 부호를 유지한 결과를 z에 담으세요. 절댓값은 다음 줄의 후보 판정에서만 사용합니다. |
| 20261221-A-04-05 | `detect_outliers.py` | df에서 target을 제외한 수치 열을 순회하며 열마다 iqr_candidates를 호출하세요. 각 열의 이름·하한·상한·후보 수를 column, lower, upper, candidates 키로 묶어 records에 한 건씩 추가하세요. |
| 20261221-A-04-06 | `compare_cleaning.py` | s의 하한 미만 값은 lower로, 상한 초과 값은 upper로 바꾸세요. 범위 안의 값과 인덱스는 유지하고 별도 결과를 clipped에 담으세요. s를 덮어쓰지 마세요. |

## 2. 실행과 결과 확인

`03_advanced` 폴더에서 실행합니다. 첫 명령은 4교시까지 남은 미구현 위치와 문법 오류를 확인합니다.

```bash
python check_progress.py --through 4
python 04_outlier_cleaning/detect_outliers.py
```

**기본 실습의 확인 기준**　Wine 경계는 59.5와 135.5, 후보는 4행입니다. 5교시에 넘길 Iris 정제본은 ID를 포함한 150행 6열입니다.

해당 교시의 `outputs/`에서 다음 파일을 확인합니다.

`cleaned.csv`, `rejected_rows.csv`, `duplicate_candidates.csv`, `cleaning_summary.json`, `wine/outlier_candidates.csv`, `wine/outlier_summary.json`, `wine/figures/iqr_boxplot.png`, `wine/figures/zscore.png`, `wine/figures/cleaning_comparison.png`, `wine/policy_comparison.csv`, `wine/all_columns_iqr.csv`

기본 실습에서 해당 교시까지의 Iris와 Dry Bean 결과를 점검합니다.

```bash
python check_submission.py --through 4
```

**수업 질문**　왜 150행에서 4행을 빼지 않나요?

4행은 Wine에서 찾은 후보입니다. 주 프로젝트는 Iris이고 검토 후보를 자동 삭제하지 않습니다. wine 하위 폴더와 cleaned.csv를 함께 보여 주세요.

**Dry Bean**　Iris의 정제 규칙과 Wine의 IQR 경계값을 다른 단위의 콩 면적에 그대로 적용하면 어떤 문제가 생길까요? Dry Bean은 8교시에 별도 스키마로 검사합니다.

## 3. 필수 문서 작성

**Word 갱신**　 `reports/preprocessing_design.docx` Outlier 및 3~4교시 항목에 Wine의 Q1/Q3, k, 경계, 후보값과 건수(기본 k=1.5에서 4행), 자동 삭제 금지 및 정책 비교 근거를 기록합니다. 주 프로젝트 정제 건수는 `cleaning_summary.json`에서 확인합니다. 기준 변경 시 `data_quality_plan.docx`의 버전/사유도 갱신합니다. `wine/figures/iqr_boxplot.png`와 정책 비교 PNG 경로·해석을 기록합니다.

강사용 `reports/`에는 작성 예시가 있습니다. 수강생은 자신의 실행 결과를 근거로 같은 이름의 양식을 완성합니다.

## 4. 완료 기준

- [ ] 해당 교시의 과제와 대표 명령 확인
- [ ] 자동 생성 파일의 실제 수치와 그래프 대조
- [ ] 문서에 판정 근거와 미확인 항목 기록
