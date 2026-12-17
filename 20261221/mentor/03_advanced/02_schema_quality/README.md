# 2교시 · 스키마와 품질 규칙

강의자료 14~22쪽　·　03_advanced

품질관리 계획서에 먼저 기준을 적고, 실제 표에서 열의 순서와 행별 조건을 검사합니다.

**수업 진행**　개념 25분 · 구현과 확인 10분 · 문서 작성 15분을 기준으로 합니다.

## 1. 정답 코드와 설명 순서

각 파일의 해설 번호 아래에 목적, 구현 방법, 확인 기준을 단계별로 적었습니다. 표는 수강생에게 안내할 내용입니다.

| 번호 | 파일 | 수행할 작업 |
|---|---|---|
| 20261221-A-02-01 | `validate_schema.py` | raw의 열 이름·개수·순서를 schema의 required 목록과 대조하세요. 하나라도 다르거나 데이터가 비어 있으면 ValueError로 중단하세요. 정상이면 다음 줄로 진행하세요. |
| 20261221-A-02-02 | `validate_schema.py` | schema의 allowed_target이 있으면 x의 지정된 label 열에서 허용값에 속한 행을 찾으세요. 결과를 행별 불리언 Series인 label_ok에 담으세요. 제한이 없으면 원래 인덱스에 맞춰 모두 True로 두세요. |
| 20261221-A-02-03 | `validate_schema.py` | complete, valid_value, label_ok에서 각각 거짓인 행의 수를 구하세요. 세 정수 값을 순서대로 COM-001, VAL-001, VAL-002 키에 연결한 사전을 rules에 담으세요. |

## 2. 실행과 결과 확인

`03_advanced` 폴더에서 실행합니다. 첫 명령은 2교시까지 남은 미구현 위치와 문법 오류를 확인합니다.

```bash
python check_progress.py --through 2
python 02_schema_quality/validate_schema.py
```

**선택 실습**　`python 02_schema_quality/cast_types.py`로 가상 변환 오류를 확인합니다.

**기본 실습의 확인 기준**　필수 열 5개가 같은 순서로 있고 150행이 유효합니다. 빈 표와 순서가 바뀐 표는 거부합니다.

해당 교시의 `outputs/`에서 다음 파일을 확인합니다.

`schema_validation.json`, `invalid_rows.csv` · 선택 실행 시 `fixture_cast_comparison.csv`

기본 실습에서 해당 교시까지의 Iris와 Dry Bean 결과를 점검합니다.

```bash
python check_submission.py --through 2
```

**수업 질문**　열이 모두 있는데도 빈 표를 거부하는 이유는 무엇인가요?

열의 일치 여부로는 관측이 한 건이라도 들어왔는지 알 수 없습니다. 빈 표가 통과하면 이후 검증에서 잘못된 성공 신호가 나올 수 있습니다.

**Dry Bean**　`02_schema_quality/schema.drybean.json`에서 `required`의 순서, `numeric`의 16열과 `label`을 찾아보세요. `AspectRation`은 원문 표기입니다. 임의로 고치면 후속 매핑이 달라집니다.

## 3. 필수 문서 작성

**Word 직접 작성(코딩 전)**　 `reports/data_quality_plan.docx`에 COM-001, VAL-001/002, UNI-001, CON-001, REC-001, ACC-001, OUT-001의 목표·검사 방법·격리·검토 기준을 작성합니다. `reports/preprocessing_design.docx`의 Load, Clean, Duplicate, Outlier, Mapping, Feature, Validate/Export 초안을 작성합니다. `schema.json`의 값과 문서 기준을 대조합니다. 출처 및 버전 검토는 담당자 업무입니다.

강사용 `reports/`에는 작성 예시가 있습니다. 수강생은 자신의 실행 결과를 근거로 같은 이름의 양식을 완성합니다.

## 4. 완료 기준

- [ ] 해당 교시의 과제와 대표 명령 확인
- [ ] 자동 생성 파일의 실제 수치와 그래프 대조
- [ ] 문서에 판정 근거와 미확인 항목 기록
