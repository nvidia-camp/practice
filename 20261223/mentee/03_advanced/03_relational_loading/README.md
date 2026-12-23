# 3교시 · Extract·Transform·관계형 적재
강의자료 v3 24~32p (실습 안내 32p) · 03_advanced

## 1. 무엇을 하는가
전처리가 완료된 자료를 DB 컬럼에 맞추어 적재합니다. 기본 INSERT / 응용 Batch / 심화 COPY+Staging.


**준비**　수신 결과와 실습 스키마 준비

**결과 해석**　기본 Iris 적재 후 별도 설정으로 Dry Bean도 적재합니다. sample_id는 정수, 측정값 16개는 실수, Class는 문자열입니다. `sql/verify_drybean.sql`로 13,611개 고유 ID와 품종 7개를 확인합니다.

**자주 틀리는 부분**　품종, 식별자를 측정값에 넣지 마세요. AspectRation은 원천 철자입니다. 적재 완료 후에는 생략 수까지 합쳐 시도 수와 대조합니다.

## 2. 코딩 실습

### VS Code에서 F5로 실행할 때

강사가 교육용 데이터 적재와 임베딩 이용 조건을 확인했다면 선택한 난이도의 .env에 다음 한 줄을 설정합니다.

~~~dotenv
CONFIRM_USE_RIGHTS=true
~~~

파일을 저장하고 기존 디버깅을 종료한 뒤 03_relational_loading/load_data.py를 F5로 다시 실행합니다. 이 값은 3~8교시 실행에 적용됩니다. 터미널에서는 해당 실행에만 --confirm-use-rights를 지정할 수도 있습니다. 설정이 없거나 false이면 실제 적재를 시작하지 않습니다.

아래 번호의 TODO를 찾아 지시문을 읽고, 같은 번호의 BEGIN과 END 사이만 구현합니다.

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-03-01 | `03_relational_loading/transformer.py` | 실제 CSV 레코드 수 확인 · raw의 행 수가 양수이면서 sm의 processed_rows와 같은지 require로 확인하세요. |
| 20261223-A-03-02 | `03_relational_loading/transformer.py` | 수치형 Feature 변환 · FEATURES의 각 이름을 키로, r에서 해당 값을 실수로 변환한 값을 항목으로 두는 사전 x를 만드세요. |
| 20261223-A-03-03 | `03_relational_loading/transformer.py` | 적재용 레코드에 내용 해시 추가 · vals에 row_with_hash를 적용한 레코드 한 개를 rows의 iris_records 목록 끝에 추가하세요. |
| 20261223-A-03-04 | `03_relational_loading/relational_loader.py` | 실제 RETURNING 행이 있을 때만 신규 1건 추가 · RETURNING의 다음 행을 한 번만 읽고 반환 행이 있으면 inserted에 1을 누적하세요. |
| 20261223-A-03-05 | `03_relational_loading/relational_loader.py` | 각 테이블의 적재 함수 연결 · 현재 cur, table, rows의 해당 목록과 level을 insert_rows에 전달해 통계를 stats의 테이블별 항목으로 저장하세요. |
| 20261223-A-03-06 | `03_relational_loading/transformer.py` | 유한한 양수 검사 · x의 모든 값이 유한하고 양수인지 require로 확인하세요. |
| 20261223-A-03-07 | `03_relational_loading/relational_loader.py` | 다중 VALUES SQL 조립 (제공 placeholder 재사용) · sql.SQL과 format으로 target, cols를 지정한 INSERT를 만들고 batch 길이만큼의 placeholders를 쉼표로 연결한 뒤 conflict까지 붙여 stmt에 담으세요. |
| 20261223-A-03-08 | `03_relational_loading/relational_loader.py` | Batch RETURNING 행 수 합산 · 현재 배치에서 cur.fetchall로 받은 실제 반환 행 수를 inserted에 누적하세요. |
| 20261223-A-03-09 | `03_relational_loading/transformer.py` | 별도 Mapping의 필드 계약 검사 · 현재 row와 fields에서 키 집합을 만들어 정확히 같은지 require로 비교하세요. |
| 20261223-A-03-10 | `03_relational_loading/transformer.py` | 원문과 Chunk offset 대응 확인 · ch와 d의 source_sha256 일치, 문자 범위 0 ≤ a < b ≤ 원문 길이, 슬라이스와 text 일치, 공백 외 내용 존재를 require로 확인하세요. |
| 20261223-A-03-11 | `03_relational_loading/relational_loader.py` | Staging의 컬럼을 대상 테이블로 옮기고 충돌은 생략 · cur.execute로 stage의 cols를 SELECT하여 target의 같은 열에 삽입하세요. sql.SQL과 format을 사용하고 WHERE TRUE 다음에 conflict를 붙이세요. |
| 20261223-A-03-12 | `03_relational_loading/relational_loader.py` | COMMIT 전 실제 저장값 재검증 · module로 7교시 validator를 가져와 verify_db에 conn과 rows를 전달하세요. |
| 20261223-A-03-13 | `03_relational_loading/bean_mapping.py` | 측정값 16개 순서 고정 · 매핑된 행 v에서 fields에 적힌 순서대로 16개 측정값만 읽어 튜플로 반환하세요. |


```bash
python check_progress.py --through 3
```

**기본 과제**　선택한 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python day04_demo.py relational --confirm-use-rights
```

**Dry Bean 연계**　같은 난이도 폴더에서 아래 명령도 실행합니다.

```bash
python day04_demo.py relational --config project.drybean.json --confirm-use-rights
```

**실환경이 준비되지 않은 경우**　현재 입력을 파일로 확인합니다. DB 적재와 임베딩은 수행하지 않습니다.

```bash
python day04_demo.py relational --offline --config project.drybean.json
```

## 3. 자동 산출물
해당 교시 폴더의 `outputs/etl_<실행ID>/`의 `etl_report.json`, input_audit.json, relational_report.json, figures/load_counts.png. 실제 실행 단계에 해당하는 파일만 생성됩니다. `latest_attempt.json`에서 가장 최근 시도의 상태를 확인하세요.

## 4. 문서 작성
reports/data_mapping.xlsx — 원천 컬럼·대상 컬럼·자료형·변환·키·예외. 기존 설계서는 변경분만 갱신.
자동 생성 JSON·CSV·PNG는 실행 증빙입니다. 문서를 직접 작성하는 과제와 구분하세요.

## 5. 완료 확인
- [ ] 해당 TODO 완료 및 실제 필요한 실행을 확인했다.
- [ ] 파일/DB/모델 결과와 보고서의 수치·상태·실행 ID가 일치한다.
- [ ] 실제 사용 권한 및 review_required/미실행 사항을 표시했다.

`reports/Dry_Bean_인수인계서.md`에서 해당 교시의 근거를 확인하고 실제 결과를 기록합니다.
