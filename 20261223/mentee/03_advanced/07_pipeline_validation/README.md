# 7교시 · 품질검증 및 Rollback
강의자료 v3 60~68p (실습 안내 68p) · 03_advanced

## 1. 무엇을 하는가
파일 검사와 실제 SQL 검사를 구분합니다. 합성 FK 오류는 TEMP 테이블에서만 시험.


**준비**　원천·매핑 결과와 DB 저장값 준비

**결과 해석**　원본 범위에서 품질 규칙과 DB 조회 결과를 대조합니다. 측정값이 같고 정답이 다른 행은 처리를 중단합니다. 현재 68쌍의 정답은 모두 HOROZ입니다.

**자주 틀리는 부분**　verify는 읽기 전용입니다. ETL-008은 8교시에서 재실행한 뒤 판정합니다. rollback의 임시 FK 오류는 의도한 검증 사례입니다.

## 2. 코딩 실습

아래 번호의 TODO를 찾아 지시문을 읽고, 같은 번호의 BEGIN과 END 사이만 구현합니다.

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-07-01 | `07_pipeline_validation/validator.py` | 실제 매핑 건수와 입력 검증 결과 비교 · 계산한 counts 사전과 audit에 기록된 counts 사전이 같은지 require로 확인하세요. |
| 20261223-A-07-02 | `07_pipeline_validation/validator.py` | 실패 후 부모·자식 변경이 모두 취소되었는지 확인 · rejected가 참이고 after와 children이 모두 0인지 require로 검사하세요. |
| 20261223-A-07-03 | `07_pipeline_validation/validator.py` | 원문 부분 문자열 대조 · d의 text를 c의 start_char부터 end_char 직전까지 잘라 c의 text와 같은지 require로 검증하세요. |
| 20261223-A-07-04 | `07_pipeline_validation/validator.py` | 예상한 FK 위반을 구분해 기록 · 예상한 ForeignKeyViolation을 잡은 위치에서 rejected를 참으로 바꾸세요. |
| 20261223-A-07-05 | `07_pipeline_validation/bean_quality.py` | 정답이 다른 동일 측정값 차단 · 같은 측정값을 가진 prev와 current의 Class가 같은지 require로 확인하세요. |


```bash
python check_progress.py --through 7
```

**기본 과제**　선택한 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python day04_demo.py verify --confirm-use-rights --with-model
python day04_demo.py rollback --confirm-use-rights
```

**Dry Bean 연계**　같은 난이도 폴더에서 아래 명령도 실행합니다.

```bash
python day04_demo.py verify --config project.drybean.json --with-model --confirm-use-rights
```

**실환경이 준비되지 않은 경우**　현재 입력을 파일로 확인합니다. DB 적재와 임베딩은 수행하지 않습니다.

```bash
python day04_demo.py verify --offline --config project.drybean.json
```

## 3. 자동 산출물
해당 교시 폴더의 `outputs/etl_<실행ID>/`의 `etl_report.json`, quality_report.json, validation_results.csv, transaction_test.json (별도 rollback 실행). 실제 실행 단계에 해당하는 파일만 생성됩니다. `latest_attempt.json`에서 가장 최근 시도의 상태를 확인하세요.

## 4. 문서 작성
reports/data_loading_report.docx — 실제 SQL 적재 건수·실행 ID·Rule별 증빙·오류·미실행 사항. 독립 품질보고서는 선택.
자동 생성 JSON·CSV·PNG는 실행 증빙입니다. 문서를 직접 작성하는 과제와 구분하세요.

## 5. 완료 확인
- [ ] 해당 TODO 완료 및 실제 필요한 실행을 확인했다.
- [ ] 파일/DB/모델 결과와 보고서의 수치·상태·실행 ID가 일치한다.
- [ ] 실제 사용 권한 및 review_required/미실행 사항을 표시했다.

읽기 전용 verify 명령에서 재실행 검사(ETL-008)는 별도 6교시 실행 증빙 및 8교시 실제 통합 재실행으로 확인합니다. 미실행 검사를 통과로 기록하지 않습니다.

각 verify / rollback 명령은 별도 실행 폴더를 생성합니다. 결과보고서에는 실제 verify 실행의 quality_report.json과 rollback 실행의 transaction_test.json을 각각 참조하세요.

`reports/Dry_Bean_인수인계서.md`에서 해당 교시의 근거를 확인하고 실제 결과를 기록합니다.
