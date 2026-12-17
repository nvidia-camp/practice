# 03_advanced · 과제 43개

과제 번호는 날짜·난이도·교시·해당 교시의 일련번호 순입니다. 선택한 난이도의 번호를 코드에서 검색하세요.

## 1교시 · 원천 탐색과 자료사전

| 번호 | 파일 | 수행할 작업 | 결과 확인 |
|---|---|---|---|
| 20261221-A-01-01 | `01_data_profiling/profile_data.py` | df의 shape에서 행과 열의 개수를 순서대로 읽으세요. 행 수를 rows, 열 수를 columns에 담아 아래 반환 사전에 연결하세요. | Iris에서는 150행과 5열입니다. 이 수치를 코드에 직접 넣지 마세요. |
| 20261221-A-01-02 | `01_data_profiling/profile_data.py` | df의 모든 셀에서 결측 여부를 판별해 전체 개수를 구하세요. 합계를 파이썬 정수 missing에 담으세요. 한 행에 두 칸이 비면 2건입니다. | 기본 Iris는 0건입니다. 열별 결과를 따로 만드는 작업은 3교시입니다. |
| 20261221-A-01-03 | `01_data_profiling/profile_data.py` | df의 모든 열이 같은 행을 묶고 각 묶음의 첫 행도 포함해 세세요. 같은 값이 두 번 이상 나온 묶음에 속한 전체 행 수를 정수 candidates에 담으세요. | Iris의 후보는 2행입니다. 아래 duplicate_excess의 초과분은 1행입니다. |
| 20261221-A-01-04 | `01_data_profiling/profile_data.py` | df의 수치형과 문자열 열을 모두 포함해 기초 통계를 구하세요. 원래 열 이름을 행 인덱스로, 통계 항목을 열로 배치한 표를 stats에 담으세요. | 문자열 item과 수치 qty가 섞인 입력에서도 두 행이 모두 있어야 합니다. |
| 20261221-A-01-05 | `01_data_profiling/profile_data.py` | df의 각 열에서 결측을 빼고 서로 다른 값이 몇 개인지 세세요. 원래 열 이름에 맞춰 stats의 unique 열에 결과를 기록하세요. | 기본 target 열은 0, 1, 2 세 종류이므로 결과가 3입니다. |
| 20261221-A-01-06 | `01_data_profiling/visualize_profile.py` | 앞에서 유한한 숫자만 골라 둔 s로 히스토그램을 그리세요. 위쪽 축 ax1에 12개 구간의 빈도를 표시하세요. 아래쪽 상자 그림은 유지하세요. | distribution.png에서 두 그래프의 가로축과 값의 범위를 비교하세요. |
| 20261221-A-01-07 | `01_data_profiling/dictionary_auto.py` | 반복문에서 현재 열 c의 이름, 현재 자료형, 결측 수를 이 순서로 구하세요. 앞의 두 항목은 문자열, 결측 수는 정수로 만들어 auto 시트에 한 행씩 추가하세요. | 대표 명령의 필수 단계입니다. Iris의 자동 추출 시트에는 제목 1행과 필드 5행이 생깁니다. |
| 20261221-A-01-08 | `01_data_profiling/bean_profile.py` | 원본 frame에는 측정값 16열과 Class가 있습니다. 행 수 rows, 전체 결측 셀 수 missing, Class별 건수 사전 counts를 구하세요. 세 값을 rows, missing, counts 순서로 반환합니다. 행 수는 행 축에서, 결측은 두 축 전체에서 세고 품종 이름을 사전의 키로 쓰세요. | 13,611행, 결측 0개, 7품종입니다. 사전의 모든 건수를 더하면 rows와 같아야 합니다. 숫자를 하드코딩하지 마세요. |


## 2교시 · 스키마와 품질 규칙

| 번호 | 파일 | 수행할 작업 | 결과 확인 |
|---|---|---|---|
| 20261221-A-02-01 | `02_schema_quality/validate_schema.py` | raw의 열 이름·개수·순서를 schema의 required 목록과 대조하세요. 하나라도 다르거나 데이터가 비어 있으면 ValueError로 중단하세요. 정상이면 다음 줄로 진행하세요. | 열 이름만 있고 행이 없는 표와 열 순서만 바뀐 표도 거부해야 합니다. |
| 20261221-A-02-02 | `02_schema_quality/validate_schema.py` | schema의 allowed_target이 있으면 x의 지정된 label 열에서 허용값에 속한 행을 찾으세요. 결과를 행별 불리언 Series인 label_ok에 담으세요. 제한이 없으면 원래 인덱스에 맞춰 모두 True로 두세요. | 기본 Iris는 0·1·2만 허용합니다. 라벨 9는 거짓이어야 합니다. |
| 20261221-A-02-03 | `02_schema_quality/validate_schema.py` | complete, valid_value, label_ok에서 각각 거짓인 행의 수를 구하세요. 세 정수 값을 순서대로 COM-001, VAL-001, VAL-002 키에 연결한 사전을 rules에 담으세요. | 한 행이 규칙 두 개를 어기면 두 항목에 각각 1건을 더하세요. |

## 3교시 · 결측과 동일값 후보

| 번호 | 파일 | 수행할 작업 | 결과 확인 |
|---|---|---|---|
| 20261221-A-03-01 | `03_missing_duplicate/missing_report.py` | df에서 열마다 비어 있는 셀의 개수를 따로 세세요. 열 이름을 인덱스로 유지하는 Series를 count에 담으세요. 전체 합계로 줄이지 마세요. | 4행 중 한 칸이 빈 열은 뒤의 계산에서 1건, 25%가 되어야 합니다. |
| 20261221-A-03-02 | `03_missing_duplicate/detect_duplicates.py` | 비교에는 columns로 전달받은 원천 열만 사용하고 sample_id는 제외하세요. 같은 값이 있는 묶음의 첫 행까지 모두 True인 행별 mask를 만드세요. 실제 행 선택은 다음 줄에서 합니다. | Iris에서 ID 102와 143이 모두 남아야 합니다. 원본 표를 수정하지 마세요. |
| 20261221-A-03-03 | `03_missing_duplicate/quarantine.py` | 같은 행의 complete, valid_value, valid_target을 모두 만족할 때만 통과시키세요. 원래 인덱스를 유지한 행별 참·거짓 결과를 good에 담으세요. | 오류를 넣은 시험 사본은 정상 148행, 격리 2행입니다. 두 표의 행 수 합도 확인하세요. |
| 20261221-A-03-04 | `03_missing_duplicate/quarantine.py` | 현재 원천 인덱스 i의 complete, valid_value, valid_target 중 거짓인 조건을 찾으세요. COM-001, VAL-001, VAL-002 중 해당 ID를 그 순서대로 세미콜론으로 연결해 reasons에 문자열 하나를 추가하세요. | 시험 사본의 첫 행은 COM-001과 VAL-001, 다음 격리 행은 VAL-002입니다. |
| 20261221-A-03-05 | `03_missing_duplicate/compare_imputation.py` | 시험용 missing에서 관측 가능한 값의 평균을 구하고 비어 있는 칸만 채우세요. 결과를 mean_filled에 담고 original과 missing은 각각 그대로 보존하세요. | 관측 수가 11에서 12로 늘고 이미 있던 11개의 값이 변하지 않았는지 확인하세요. |
| 20261221-A-03-06 | `03_missing_duplicate/bean_duplicates.py` | 식별자 추가 전 원본 frame의 17열 전체를 비교하세요. 같은 묶음의 첫 행도 표시한 불리언 Series를 mask에 담습니다. 각 묶음에서 첫 행만 남긴다고 가정할 때 나머지 행 수를 정수 extra로 계산하고 mask, extra 순서로 반환합니다. 원본을 삭제하거나 정렬하지 마세요. | True인 행은 136개, extra는 68개입니다. 세 행이 같은 경우라면 후보 3개와 초과 2개가 됩니다. |


## 4교시 · 이상치 후보와 정제

| 번호 | 파일 | 수행할 작업 | 결과 확인 |
|---|---|---|---|
| 20261221-A-04-01 | `04_outlier_cleaning/detect_outliers.py` | 수치열 s에서 누적 비율 25%와 75%에 해당하는 값을 순서대로 구하세요. 작은 쪽을 q1, 큰 쪽을 q3에 담아 아래 경계 계산에 사용하세요. | Wine magnesium의 q1은 88, q3은 107입니다. |
| 20261221-A-04-02 | `04_outlier_cleaning/detect_outliers.py` | 위에서 구한 두 사분위수로 중앙 50% 구간의 폭을 구하세요. 상위 사분위수에서 하위 사분위수를 뺀 값을 iqr에 담으세요. | 기본 magnesium의 폭은 19입니다. 폭은 음수가 될 수 없습니다. |
| 20261221-A-04-03 | `04_outlier_cleaning/detect_outliers.py` | s에서 lower 미만이거나 upper 초과인 값만 후보로 표시하세요. 행별 불리언 결과를 mask에 담으세요. 경계와 같은 값은 후보에서 제외하세요. | 기본 경계는 59.5와 135.5입니다. 후보 4행은 검토를 위해 그대로 보존합니다. |
| 20261221-A-04-04 | `04_outlier_cleaning/detect_outliers.py` | s의 각 값이 평균에서 얼마나 떨어져 있는지를 앞에서 검사한 모집단 표준편차 std 단위로 나타내세요. 부호를 유지한 결과를 z에 담으세요. 절댓값은 다음 줄의 후보 판정에서만 사용합니다. | 평균보다 작은 값은 음수입니다. 같은 값만 있는 열은 앞의 예외 처리로 중단됩니다. |
| 20261221-A-04-05 | `04_outlier_cleaning/detect_outliers.py` | df에서 target을 제외한 수치 열을 순회하며 열마다 iqr_candidates를 호출하세요. 각 열의 이름·하한·상한·후보 수를 column, lower, upper, candidates 키로 묶어 records에 한 건씩 추가하세요. | 기본 Wine은 13행이며 magnesium 행의 후보 수는 4입니다. |
| 20261221-A-04-06 | `04_outlier_cleaning/compare_cleaning.py` | s의 하한 미만 값은 lower로, 상한 초과 값은 upper로 바꾸세요. 범위 안의 값과 인덱스는 유지하고 별도 결과를 clipped에 담으세요. s를 덮어쓰지 마세요. | 기본 Wine에서는 178행을 유지하면서 값 4개만 바뀝니다. |

## 5교시 · 결합과 그룹별 집계

| 번호 | 파일 | 수행할 작업 | 결과 확인 |
|---|---|---|---|
| 20261221-A-05-01 | `05_data_integration/merge_labels.py` | clean을 왼쪽, lookup을 오른쪽에 놓고 label 열로 왼쪽 결합하세요. 오른쪽 키가 중복되면 거부하는 다대일 검사를 켜고, 일치 여부를 담은 _merge 열까지 포함해 merged에 저장하세요. | 기본 Iris는 150행 그대로입니다. 없는 키는 누락되지 않고 left_only로 남아야 합니다. |
| 20261221-A-05-02 | `05_data_integration/merge_labels.py` | merged의 _merge 열에서 두 표에 모두 존재한다는 뜻인 both가 아닌 행을 세세요. 미매칭 건수를 정수 unmatched에 담으세요. 이 단계에서는 _merge 열을 지우지 마세요. | 기본 결합은 0건입니다. 키 하나가 빠졌다면 그 키에 해당하는 원천 행이 모두 집계돼야 합니다. |
| 20261221-A-05-03 | `05_data_integration/merge_labels.py` | 결합 전 clean과 결합 후 merged의 행 수를 비교하고 unmatched도 확인하세요. 행 수가 달라졌거나 미매칭이 한 건이라도 있으면 ValueError로 중단하세요. | 오른쪽에서 키를 하나 빼면 행 수가 그대로여도 중단돼야 합니다. |
| 20261221-A-05-04 | `05_data_integration/aggregate.py` | df를 group으로 묶고 field의 행 수·평균·최솟값·최댓값을 구하세요. 그룹 열을 일반 열로 유지하고 count, mean, minimum, maximum 순서로 구성한 표를 summary에 담으세요. | 기본 class_summary.csv는 species를 포함한 5열과 품종 3행입니다. 각 품종은 50건입니다. |
| 20261221-A-05-05 | `05_data_integration/flatten_geo.py` | g 안의 features 목록을 꺼내 각 객체가 한 행이 되도록 중첩 필드를 펼치세요. 중첩 키를 점으로 연결한 표를 flat에 담고 좌표 목록은 여러 행으로 분해하지 마세요. | id, properties.name, geometry.type을 선택할 수 있어야 합니다. 제공 자료는 58행입니다. |

## 6교시 · 파생 특성과 누수 예방

| 번호 | 파일 | 수행할 작업 | 결과 확인 |
|---|---|---|---|
| 20261221-A-06-01 | `06_feature_engineering/make_features.py` | 스키마가 고른 입력 열 a와 b의 같은 행끼리 곱하세요. 원래 인덱스를 유지한 결과를 v에 담으세요. 열 이름을 직접 고정하지 마세요. | 기본 첫 행의 길이 1.4와 폭 0.2에서 약 0.28이 나옵니다. |
| 20261221-A-06-02 | `06_feature_engineering/make_features.py` | 분모 b의 어느 행에라도 0이 있으면 나누기 전에 ValueError로 중단하세요. 모두 통과하면 같은 행에서 a를 b로 나눈 값을 v에 담으세요. 분모를 임의로 바꾸지 마세요. | Iris 첫 행의 비율은 약 7입니다. 분모가 0인 예는 단위 테스트로 확인하세요. |
| 20261221-A-06-03 | `06_feature_engineering/make_features.py` | 각 연산으로 얻은 v의 전체 값을 새 열에 대입하기 전에 검사하세요. 결측이나 양·음의 무한대가 하나라도 있으면 ValueError로 중단하세요. | 모든 값이 유한할 때만 다음 줄에서 새 열을 저장합니다. |
| 20261221-A-06-04 | `06_feature_engineering/compare_scaling.py` | Wine의 s에서 평균을 빼고 모집단 표준편차로 나눠 z에 담으세요. 원래 s와 아래 Min-Max 계산은 유지하세요. 결과는 분포 비교에만 사용합니다. | z의 평균은 약 0, 모집단 표준편차는 약 1입니다. scaling_comparison.png를 확인하세요. |

## 7교시 · 품질 판정과 근거

| 번호 | 파일 | 수행할 작업 | 결과 확인 |
|---|---|---|---|
| 20261221-A-07-01 | `07_data_validation/quality_gate.py` | checks 안에서 status가 정확히 "failed"인 항목을 찾으세요. 하나라도 있으면 즉시 "failed"를 반환하세요. 없을 때만 아래 검토 조건으로 진행하세요. | review_required가 참이고 실패 항목도 있을 때 최종 결과는 반드시 failed입니다. |
| 20261221-A-07-02 | `07_data_validation/quality_check.py` | row_checks가 반환한 valid_value에서 참인 행만 세세요. 정수 valid_rows에 담아 다음 줄의 VAL-001에 전달하세요. 다른 규칙의 마스크와 섞지 마세요. | 기본 Iris에서는 유효 행 수와 가공 행 수 n이 모두 150입니다. |
| 20261221-A-07-03 | `07_data_validation/quality_check.py` | processed의 sample_id가 전체 표에서 한 번씩만 나타나는지 검사하세요. 중복이 없을 때만 참이 되는 불리언 하나를 unique에 담으세요. | 두 행의 측정값이 같더라도 ID가 서로 다르면 이 검사는 통과할 수 있습니다. |
| 20261221-A-07-04 | `07_data_validation/quality_check.py` | raw 행 수가 clean과 rejected의 행 수 합인지, clean 행 수가 가공 행 수 n과 같은지 확인하세요. 두 등식이 맞고 n이 0보다 클 때만 counts_ok를 참으로 두세요. | 입력·정제·격리·가공이 모두 0행이면 두 등식이 맞아도 거짓이어야 합니다. |
| 20261221-A-07-05 | `07_data_validation/quality_check.py` | 정제 ID cids와 격리 ID rids가 겹치지 않고 합치면 1부터 원천 행 수까지가 되는지 확인하세요. clean과 rejected 각각의 ID가 유일하고 cids가 가공 ID pids와도 같을 때만 ids_ok를 참으로 두세요. | 행 수를 유지한 채 ID 하나를 다른 번호로 바꿔도 검사가 실패해야 합니다. |
| 20261221-A-07-06 | `07_data_validation/quality_check.py` | expected와 processed에서 f의 name으로 고른 실제 열을 행별로 대조하세요. n이 양수이고 양쪽 모두 유한하며 상대 허용오차 1e-9, 절대 허용오차 1e-10 이내일 때만 correct를 참으로 두세요. | 계산값을 임의로 한 곳만 바꿔도 해당 수식 규칙이 실패해야 합니다. |

## 8교시 · 통합 실행과 재현성

| 번호 | 파일 | 수행할 작업 | 결과 확인 |
|---|---|---|---|
| 20261221-A-08-01 | `08_preprocessing_pipeline/run_preprocessing.py` | 현재 입력과 규칙이 담긴 ctx, 이번 실행의 저장 폴더 out으로 4교시 clean_project를 호출하세요. 정제본 clean, 격리본 rejected, 동일값 후보 candidates 순서로 세 결과를 받으세요. | 기본 결과는 150행, 0행, 2행입니다. 후보 2행은 이미 정제본에 포함돼 있습니다. |
| 20261221-A-08-02 | `08_preprocessing_pipeline/run_preprocessing.py` | 5교시 merge_labels에 정제본 clean과 현재 규칙 ctx.schema를 전달하세요. 반환되는 결합 표를 merged에, 결합 건수와 상태를 담은 사전을 merge_report에 받으세요. | 다음 두 저장 줄에서 각각 merged.csv와 merge_report.json으로 기록되는지 확인하세요. |
| 20261221-A-08-03 | `08_preprocessing_pipeline/run_preprocessing.py` | 6교시에서 읽은 previous와 통합 실행의 processed를 행·열 순서와 값까지 비교하세요. 자료형 차이는 허용하며 상대 허용오차 1e-9, 절대 허용오차 1e-10을 적용하세요. 다르면 AssertionError로 중단하세요. | --compare-previous로 실행했을 때 비교를 통과한 경우에만 다음 줄이 pass를 기록합니다. |
| 20261221-A-08-04 | `08_preprocessing_pipeline/run_preprocessing.py` | out 아래 하위 폴더까지 모든 일반 파일을 수집하세요. 루트의 preprocessing_manifest.json 자체는 제외하세요. out 기준 상대 경로를 슬래시 형식의 키로, sha256 함수로 구한 해시를 값으로 묶어 manifest의 files에 저장하세요. | processed.csv와 figures 폴더의 그림도 포함하세요. 기본 실행은 13개이며 고정 개수로 작성하지 마세요. |
| 20261221-A-08-05 | `08_preprocessing_pipeline/bean_transfer.py` | processed는 sample_id, 16개 측정값, Class 순서의 표입니다. schema의 numeric 목록을 읽어 열 이름과 순서를 정하세요. 모든 행에서 해당 열만 같은 순서로 선택한 독립적인 DataFrame을 반환합니다. 원본과 전달 CSV는 그대로 두세요. | 13,611 × 16입니다. 식별자와 정답이 포함되지 않아야 합니다. 12/23에 넘기는 processed.csv는 여전히 18열입니다. |

