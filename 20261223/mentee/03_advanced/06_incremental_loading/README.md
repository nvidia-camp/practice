# 6교시 · 증분 적재·멱등성
강의자료 v3 51~59p (실습 안내 59p) · 03_advanced

## 1. 무엇을 하는가
본 테이블을 삭제하지 않고 임시 Key 테이블로 최초/추가/재실행을 검증합니다. 실제 관계형/벡터 재실행 신규 0 확인.


**준비**　관계형 데이터와 청크 키 준비

**결과 해석**　임시 표에서 PDF 426건, HTML 추가 1건, 같은 입력 재시도 0건을 확인합니다. 통합 실행에서는 정형 데이터도 반복 검증합니다.

**자주 틀리는 부분**　중복 측정값 68쌍과 동일 키 재삽입은 다른 문제입니다. 생략 수가 기존 측정값을 삭제한 개수라는 뜻은 아닙니다.

## 2. 코딩 실습

아래 번호의 TODO를 찾아 지시문을 읽고, 같은 번호의 BEGIN과 END 사이만 구현합니다.

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-06-01 | `06_incremental_loading/incremental_loader.py` | 아직 보지 않은 신규 Key 집합 · 이번 ids에서 중복을 없앤 뒤 이미 처리한 seen을 제외한 집합을 new에 넣으세요. |
| 20261223-A-06-02 | `06_incremental_loading/incremental_loader.py` | 동일 입력에서 모든 신규 수가 0인지 검사 · rel의 stats 내 모든 표에서 inserted가 0이고 attempted가 skipped와 같은지 require로 확인하세요. |
| 20261223-A-06-03 | `06_incremental_loading/incremental_loader.py` | 실제 SQL 수치와 파일 기반 계획 대조 · 실제 SQL과 파일 계획을 순서대로 짝지어 신규·생략·최종 누적 건수가 모두 같은지 require로 확인하세요. |
| 20261223-A-06-04 | `06_incremental_loading/incremental_loader.py` | 변경된 원천/규칙/모델 계약 항목 감지 · 원천 해시·규칙 버전·스키마 해시·청크 계약·모델 키 중 old와 new의 값이 달라진 키만 changes 집합에 모으세요. |


```bash
python check_progress.py --through 6
```

**기본 과제**　선택한 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python day04_demo.py incremental --confirm-use-rights
```

**실환경이 준비되지 않은 경우**　현재 입력을 파일로 확인합니다. DB 적재와 임베딩은 수행하지 않습니다.

```bash
python day04_demo.py incremental --offline
```

## 3. 자동 산출물
해당 교시 폴더의 `outputs/etl_<실행ID>/`의 `etl_report.json`, incremental_plan.json, incremental_report.json, figures/incremental_comparison.png (Advanced: change_policy.json). 실제 실행 단계에 해당하는 파일만 생성됩니다. `latest_attempt.json`에서 가장 최근 시도의 상태를 확인하세요.

## 4. 문서 작성
별도 필수 문서 없음. 원천/규칙/모델 변경 시에만 data_change_log.xlsx 작성. 실제 신규/생략은 자동 기록 참조.
자동 생성 JSON·CSV·PNG는 실행 증빙입니다. 문서를 직접 작성하는 과제와 구분하세요.

## 5. 완료 확인
- [ ] 해당 TODO 완료 및 실제 필요한 실행을 확인했다.
- [ ] 파일/DB/모델 결과와 보고서의 수치·상태·실행 ID가 일치한다.
- [ ] 실제 사용 권한 및 review_required/미실행 사항을 표시했다.
