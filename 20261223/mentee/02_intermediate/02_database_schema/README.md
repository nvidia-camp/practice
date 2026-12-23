# 2교시 · PostgreSQL·pgvector·Schema
강의자료 v3 15~23p (실습 안내 23p) · 02_intermediate

## 1. 무엇을 하는가
기존 서비스가 아닌 교육 전용 day04_etl DB에서 테이블과 제약을 확인합니다.


**준비**　설계와 해시 검사를 마친 후

**결과 해석**　실제 DB에 접속해 pgvector와 13개 테이블의 열, 기본 키, 외래 키를 검사합니다. 두 정형 테이블은 source_files를 참조합니다.

**자주 틀리는 부분**　서버의 vector 확장과 Python 드라이버를 구분하세요. 관리용 postgres가 아닌 교육용 day04_etl에서 활성화했는지 확인합니다.

## 2. 코딩 실습

아래 번호의 TODO를 찾아 지시문을 읽고, 같은 번호의 BEGIN과 END 사이만 구현합니다.

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-I-02-01 | `common/database.py` | 현재 연결된 DB가 day04_etl인지 검사 · 쿼리 결과 db가 교육용 이름 day04_etl과 같은지 require로 확인하세요. |
| 20261223-I-02-02 | `common/database.py` | 조회 결과의 테이블 이름 집합 만들기 · inventory의 각 행에서 table 항목만 뽑아 이름 집합 names를 만드세요. |


```bash
python check_progress.py --through 2
```

**기본 과제**　선택한 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python day04_demo.py dbcheck
```

**실환경이 준비되지 않은 경우**　DB 상태를 미실행으로 기록합니다.

```bash
python day04_demo.py dbcheck --offline
```

## 3. 자동 산출물
해당 교시 폴더의 `outputs/etl_<실행ID>/`의 `etl_report.json`, dbcheck.json, schema_inventory.csv. 실제 실행 단계에 해당하는 파일만 생성됩니다. `latest_attempt.json`에서 가장 최근 시도의 상태를 확인하세요.

## 4. 문서 작성
reports/table_specification.xlsx — 핵심 테이블·자료형·PK/FK·제약. DB 설계서는 필요시에만 optional_templates에서 복사.
자동 생성 JSON·CSV·PNG는 실행 증빙입니다. 문서를 직접 작성하는 과제와 구분하세요.

## 5. 완료 확인
- [ ] 해당 TODO 완료 및 실제 필요한 실행을 확인했다.
- [ ] 파일/DB/모델 결과와 보고서의 수치·상태·실행 ID가 일치한다.
- [ ] 실제 사용 권한 및 review_required/미실행 사항을 표시했다.
