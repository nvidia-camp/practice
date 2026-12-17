# 5교시 · 결합과 그룹별 집계

강의자료 40~48쪽　·　03_advanced

4교시 정제본에 라벨 이름을 붙이고 품종별 꽃잎 길이의 건수·평균·최솟값·최댓값을 집계합니다.

**수업 진행**　개념 20분 · 구현과 확인 20분 · 문서 작성 10분을 기준으로 합니다.

## 1. 정답 코드와 설명 순서

각 파일의 해설 번호 아래에 목적, 구현 방법, 확인 기준을 단계별로 적었습니다. 표는 수강생에게 안내할 내용입니다.

| 번호 | 파일 | 수행할 작업 |
|---|---|---|
| 20261221-A-05-01 | `merge_labels.py` | clean을 왼쪽, lookup을 오른쪽에 놓고 label 열로 왼쪽 결합하세요. 오른쪽 키가 중복되면 거부하는 다대일 검사를 켜고, 일치 여부를 담은 _merge 열까지 포함해 merged에 저장하세요. |
| 20261221-A-05-02 | `merge_labels.py` | merged의 _merge 열에서 두 표에 모두 존재한다는 뜻인 both가 아닌 행을 세세요. 미매칭 건수를 정수 unmatched에 담으세요. 이 단계에서는 _merge 열을 지우지 마세요. |
| 20261221-A-05-03 | `merge_labels.py` | 결합 전 clean과 결합 후 merged의 행 수를 비교하고 unmatched도 확인하세요. 행 수가 달라졌거나 미매칭이 한 건이라도 있으면 ValueError로 중단하세요. |
| 20261221-A-05-04 | `aggregate.py` | df를 group으로 묶고 field의 행 수·평균·최솟값·최댓값을 구하세요. 그룹 열을 일반 열로 유지하고 count, mean, minimum, maximum 순서로 구성한 표를 summary에 담으세요. |
| 20261221-A-05-05 | `flatten_geo.py` | g 안의 features 목록을 꺼내 각 객체가 한 행이 되도록 중첩 필드를 펼치세요. 중첩 키를 점으로 연결한 표를 flat에 담고 좌표 목록은 여러 행으로 분해하지 마세요. |

## 2. 실행과 결과 확인

`03_advanced` 폴더에서 실행합니다. 첫 명령은 5교시까지 남은 미구현 위치와 문법 오류를 확인합니다.

```bash
python check_progress.py --through 5
python 05_data_integration/aggregate.py
```

대표 명령이 지도 객체 58행을 펼치고 두 원천의 동일성도 확인합니다. 같은 관측을 담은 Iris CSV와 Excel을 이어 붙이면 관측 수가 두 배가 되므로 한쪽만 주 원천으로 사용합니다.

**선택 실습**　실제 18일 저장 날씨 응답이 있을 때 `python 05_data_integration/weather_to_table.py "data/raw/previous_collection/weather_raw.json"`. 실제 파일명과 경로로 바꿉니다. 미확보면 건너뜁니다.

**기본 실습의 확인 기준**　결합 결과 150행 7열, 미매칭 0건입니다. class_summary.csv는 species, count, mean, minimum, maximum 순서로 품종 3행을 담습니다.

해당 교시의 `outputs/`에서 다음 파일을 확인합니다.

`merged.csv`, `merge_report.json`, `class_summary.csv`, `figures/class_summary.png`, `cities.csv`, `excel_comparison.json`

기본 실습에서 해당 교시까지의 Iris와 Dry Bean 결과를 점검합니다.

```bash
python check_submission.py --through 5
```

**수업 질문**　행 수가 같으면 결합은 정상인가요?

왼쪽 결합은 키가 없어도 원천 행을 보존합니다. 오른쪽 키의 유일성, 결합 전후 건수, 미매칭 수를 따로 확인합니다.

**Dry Bean**　`sample_id`는 원본 순서로 생성합니다. Iris의 1번과 Dry Bean의 1번은 서로 다른 관측입니다. 두 표를 이 번호로 결합하지 마세요.

## 3. 필수 문서 작성

**Excel 직접 작성(결합 전/후)**　 `reports/data_mapping.xlsx`에서 원천→목적 필드, Key, N:1, 라벨 대응, 미매칭 정책, 검증 기준을 작성합니다. `reports/preprocessing_design.docx` Mapping 및 5~6교시 갱신 칸에 실제 행 수/미매칭 수와 `merge_report.json` 경로를 기록합니다. `figures/class_summary.png`를 검토 자료로 사용합니다. Lookup 없는 자율 데이터는 해당 없음과 이유를 적습니다.

강사용 `reports/`에는 작성 예시가 있습니다. 수강생은 자신의 실행 결과를 근거로 같은 이름의 양식을 완성합니다.

## 4. 완료 기준

- [ ] 해당 교시의 과제와 대표 명령 확인
- [ ] 자동 생성 파일의 실제 수치와 그래프 대조
- [ ] 문서에 판정 근거와 미확인 항목 기록
