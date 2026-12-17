# 3교시 · 결측과 동일값 후보

강의자료 23~31쪽　·　03_advanced

실제 원천의 결측과 동일값 후보를 검토하고, 오류를 넣은 별도 사본의 격리 사유를 비교합니다.

**수업 진행**　개념 20분 · 구현과 확인 20분 · 문서 작성 10분을 기준으로 합니다.

## 1. 정답 코드와 설명 순서

각 파일의 해설 번호 아래에 목적, 구현 방법, 확인 기준을 단계별로 적었습니다. 표는 수강생에게 안내할 내용입니다.

| 번호 | 파일 | 수행할 작업 |
|---|---|---|
| 20261221-A-03-01 | `missing_report.py` | df에서 열마다 비어 있는 셀의 개수를 따로 세세요. 열 이름을 인덱스로 유지하는 Series를 count에 담으세요. 전체 합계로 줄이지 마세요. |
| 20261221-A-03-02 | `detect_duplicates.py` | 비교에는 columns로 전달받은 원천 열만 사용하고 sample_id는 제외하세요. 같은 값이 있는 묶음의 첫 행까지 모두 True인 행별 mask를 만드세요. 실제 행 선택은 다음 줄에서 합니다. |
| 20261221-A-03-03 | `quarantine.py` | 같은 행의 complete, valid_value, valid_target을 모두 만족할 때만 통과시키세요. 원래 인덱스를 유지한 행별 참·거짓 결과를 good에 담으세요. |
| 20261221-A-03-04 | `quarantine.py` | 현재 원천 인덱스 i의 complete, valid_value, valid_target 중 거짓인 조건을 찾으세요. COM-001, VAL-001, VAL-002 중 해당 ID를 그 순서대로 세미콜론으로 연결해 reasons에 문자열 하나를 추가하세요. |
| 20261221-A-03-05 | `compare_imputation.py` | 시험용 missing에서 관측 가능한 값의 평균을 구하고 비어 있는 칸만 채우세요. 결과를 mean_filled에 담고 original과 missing은 각각 그대로 보존하세요. |
| 20261221-A-03-06 | `bean_duplicates.py` | 식별자 추가 전 원본 frame의 17열 전체를 비교하세요. 같은 묶음의 첫 행도 표시한 불리언 Series를 mask에 담습니다. 각 묶음에서 첫 행만 남긴다고 가정할 때 나머지 행 수를 정수 extra로 계산하고 mask, extra 순서로 반환합니다. 원본을 삭제하거나 정렬하지 마세요. |

## 2. 실행과 결과 확인

`03_advanced` 폴더에서 실행합니다. 첫 명령은 3교시까지 남은 미구현 위치와 문법 오류를 확인합니다.

```bash
python check_progress.py --through 3
python 03_missing_duplicate/missing_report.py
```

**기본 실습의 확인 기준**　원천은 격리 0행, 동일값 후보 ID는 102·143입니다. 시험 사본의 격리 2행을 원천 오류로 보고하지 마세요.

해당 교시의 `outputs/`에서 다음 파일을 확인합니다.

`missing_report.csv`, `duplicate_candidates.csv`, `rejected_rows.csv`, `missing_duplicate_summary.json`, `fixtures/figures/missing_comparison.png`, `fixtures/figures/timeseries_missing.png`, `fixtures/fixture_rejected_rows.csv`, `fixtures/imputation_comparison.csv`

기본 실습에서 해당 교시까지의 Iris와 Dry Bean 결과를 점검합니다.

**Dry Bean**　`outputs/dry_bean/candidates.csv`와 `review.json`을 대조하세요. 원본 17열이 모두 같은 쌍은 68개입니다. 첫 행까지 표시하면 후보 136행, 한 행씩 남긴다고 가정하면 초과분 68행입니다. 원천에서 삭제한 행은 0개입니다.

`reports/Dry_Bean_검토기록.md`의 3교시 항목을 확인합니다.

```bash
python dry_bean.py review
python check_submission.py --through 3
```

**수업 질문**　격리 2행인데 규칙별 위반 건수의 합은 왜 3인가요?

첫 시험 행의 변환 실패는 필수값 누락과 수치 검증 실패를 동시에 일으킵니다. 다음 행의 라벨 9는 허용 목록을 벗어납니다.

## 3. 필수 문서 작성

**Word 갱신(전/후)**　 2교시 `reports/preprocessing_design.docx`의 Clean/Duplicate 항목 및 3~4교시 갱신 칸에 결측·중복 정책, 비교 subset, 후보와 초과 행의 차이, 격리 결과 및 근거를 기록합니다. 실제 결과와 `fixtures/`의 오류 주입 결과를 분리합니다. `fixtures/figures/missing_comparison.png`는 교육용 사본이라는 설명과 함께 첨부합니다.

강사용 `reports/`에는 작성 예시가 있습니다. 수강생은 자신의 실행 결과를 근거로 같은 이름의 양식을 완성합니다.

## 4. 완료 기준

- [ ] 해당 교시의 과제와 대표 명령 확인
- [ ] 자동 생성 파일의 실제 수치와 그래프 대조
- [ ] 문서에 판정 근거와 미확인 항목 기록
