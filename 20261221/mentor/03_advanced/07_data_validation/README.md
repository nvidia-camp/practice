# 7교시 · 품질 판정과 근거

강의자료 57~65쪽　·　03_advanced

4교시 정제·격리·후보 표와 6교시 가공본을 대조해 품질관리 계획서의 규칙별 결과를 기록합니다.

**수업 진행**　개념 15분 · 구현과 확인 20분 · 문서 작성 15분을 기준으로 합니다.

## 1. 정답 코드와 설명 순서

각 파일의 해설 번호 아래에 목적, 구현 방법, 확인 기준을 단계별로 적었습니다. 표는 수강생에게 안내할 내용입니다.

| 번호 | 파일 | 수행할 작업 |
|---|---|---|
| 20261221-A-07-01 | `quality_gate.py` | checks 안에서 status가 정확히 "failed"인 항목을 찾으세요. 하나라도 있으면 즉시 "failed"를 반환하세요. 없을 때만 아래 검토 조건으로 진행하세요. |
| 20261221-A-07-02 | `quality_check.py` | row_checks가 반환한 valid_value에서 참인 행만 세세요. 정수 valid_rows에 담아 다음 줄의 VAL-001에 전달하세요. 다른 규칙의 마스크와 섞지 마세요. |
| 20261221-A-07-03 | `quality_check.py` | processed의 sample_id가 전체 표에서 한 번씩만 나타나는지 검사하세요. 중복이 없을 때만 참이 되는 불리언 하나를 unique에 담으세요. |
| 20261221-A-07-04 | `quality_check.py` | raw 행 수가 clean과 rejected의 행 수 합인지, clean 행 수가 가공 행 수 n과 같은지 확인하세요. 두 등식이 맞고 n이 0보다 클 때만 counts_ok를 참으로 두세요. |
| 20261221-A-07-05 | `quality_check.py` | 정제 ID cids와 격리 ID rids가 겹치지 않고 합치면 1부터 원천 행 수까지가 되는지 확인하세요. clean과 rejected 각각의 ID가 유일하고 cids가 가공 ID pids와도 같을 때만 ids_ok를 참으로 두세요. |
| 20261221-A-07-06 | `quality_check.py` | expected와 processed에서 f의 name으로 고른 실제 열을 행별로 대조하세요. n이 양수이고 양쪽 모두 유한하며 상대 허용오차 1e-9, 절대 허용오차 1e-10 이내일 때만 correct를 참으로 두세요. |

## 2. 실행과 결과 확인

`03_advanced` 폴더에서 실행합니다. 첫 명령은 7교시까지 남은 미구현 위치와 문법 오류를 확인합니다.

```bash
python check_progress.py --through 7
python 07_data_validation/quality_check.py
```

**기본 실습의 확인 기준**　기본 판정은 review_required이고 approved는 false입니다. 독립적인 정확성·적시성 확인 2건은 not_checked로 유지합니다.

해당 교시의 `outputs/`에서 다음 파일을 확인합니다.

`quality_report.json`, `validation_results.csv`

기본 실습에서 해당 교시까지의 Iris와 Dry Bean 결과를 점검합니다.

```bash
python check_submission.py --through 7
```

**수업 질문**　검토 사유와 실패가 겹치면 무엇을 우선하나요?

failed 한 건이면 전체가 failed입니다. 실패가 없을 때에만 검토 필요와 미검증을 살핍니다. 기술적 검사가 끝나도 업무 승인 여부는 별도입니다.

**Dry Bean**　`review_required`는 같은 값이 실제로 같은 콩인지 추가 근거가 필요하다는 뜻입니다. 후보가 정제본에도 있으므로 후보 수를 정제 행 수에 다시 더하지 않습니다.

## 3. 필수 문서 작성

**Word 직접 작성**　 `reports/quality_assessment_report.docx`에 2교시 계획서의 Rule ID별 목표, `quality_report.json` 및 `validation_results.csv`의 실제 결과·판정·후속 조치를 기록합니다. 4교시 실제 Wine 그래프 또는 6교시 Feature PNG를 근거로 삽입하고 대상이 무엇인지 명시합니다. `not_checked`를 pass로 바꾸지 않습니다.

강사용 `reports/`에는 작성 예시가 있습니다. 수강생은 자신의 실행 결과를 근거로 같은 이름의 양식을 완성합니다.

## 4. 완료 기준

- [ ] 해당 교시의 과제와 대표 명령 확인
- [ ] 자동 생성 파일의 실제 수치와 그래프 대조
- [ ] 문서에 판정 근거와 미확인 항목 기록
