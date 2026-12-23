# 1교시 · ETL 설계 및 입력 확인
강의자료 v3 6~14p (실습 안내 14p) · 03_advanced

## 1. 무엇을 하는가
담당자가 넘긴 실제 파일의 무결성과 건수부터 확인합니다. 아직 DB에 쓰지 않습니다.


**준비**　1교시 준비와 자료 수신

**결과 해석**　파일별 해시와 입력 수를 먼저 확인합니다. Iris와 Dry Bean에는 각각 원천 1개와 비정형 공통 원천 4개가 연결됩니다.

**자주 틀리는 부분**　수신에 실패하면 12/21 전체 실행 폴더와 latest.json, handoff.json을 확인합니다. CSV만 복사하면 근거가 사라집니다.

## 2. 코딩 실습

아래 번호의 TODO를 찾아 지시문을 읽고, 같은 번호의 BEGIN과 END 사이만 구현합니다.

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-01-01 | `01_etl_design/extractor.py` | CSV 레코드 개수 반환 · path의 CSV에서 머리글을 제외한 데이터 행 수를 정수로 반환하세요. |
| 20261223-A-01-02 | `01_etl_design/extractor.py` | JSONL의 Chunk 개수 계산 · u 아래 chunks.jsonl을 읽고 전체 레코드 수를 count에 넣으세요. |
| 20261223-A-01-03 | `01_etl_design/extractor.py` | Day03 Manifest의 outputs 해시 전체 검사 · check_hashes로 u 아래 파일과 um의 outputs 해시 목록을 대조하세요. |
| 20261223-A-01-04 | `01_etl_design/extractor.py` | 수집 성공 파일의 SHA-256 비교 · p가 실제 파일이고 sha로 계산한 해시와 item의 sha256이 같은지 require로 검사하세요. |
| 20261223-A-01-05 | `01_etl_design/extractor.py` | 기술검사 실패 입력 차단 · uq의 trace_errors와 empty_chunks가 0이고 raw_unchanged가 참인지 require로 확인하세요. |
| 20261223-A-01-06 | `01_etl_design/bean_input.py` | 원본 보존과 전달 열 수 검사 · sm의 input_rows와 processed_rows가 모두 13,611이고 processed_columns가 18인지 require로 확인하세요. |


```bash
python check_progress.py --through 1
```

### 12/21 개인 작업본과 동봉본 중 하나 선택

1교시 과제를 먼저 구현하세요. 아래 두 방식 중 하나만 실행합니다. 12/21에서 `python dry_bean.py verify`를 통과했다면 같은 난이도의 폴더 또는 검증된 `handoff_…` 폴더를 지정하세요. 경로는 본인의 실제 위치로 고칩니다.

```bash
python dry_bean.py receive --day21 "C:/workspace/20261221_Structured_Data_Processing_v2_mentee/mentee/03_advanced"
```

개인 작업본이 없다면 `.env`의 `DAY21_LEVEL`을 주석 처리하고 다음 명령을 씁니다.

```bash
unset DAY21_LEVEL
python dry_bean.py receive
```

명령 인수, 환경변수, 동봉본 순으로 선택합니다. `outputs/day21/latest.json`의 `origin`은 개인 작업본이면 `personal`, 기본 검수본이면 `bundled`입니다. 개인 경로 또는 해시 확인이 실패하면 자동 전환하지 않습니다. 경로와 원천을 복구해 다시 수신하세요. 기본 검수본은 12/21 Basic에서 만든 동일한 표를 세 난이도가 공유합니다. 각자 선택한 12/23 난이도의 적재 방식이 적용됩니다.

**기본 과제**　선택한 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python day04_demo.py audit
```

**Dry Bean 연계**　같은 난이도 폴더에서 아래 명령도 실행합니다.

```bash
python day04_demo.py audit --config project.drybean.json
```

## 3. 자동 산출물
해당 교시 폴더의 `outputs/etl_<실행ID>/`의 `etl_report.json`, input_audit.json, figures/input_counts.png. 실제 실행 단계에 해당하는 파일만 생성됩니다. `latest_attempt.json`에서 가장 최근 시도의 상태를 확인하세요.

## 4. 문서 작성
reports/etl_pipeline_design.docx — 입력 위치·처리 순서·품질 기준·실패 처리. 이전 수집/전처리 계획서 재작성 금지.
자동 생성 JSON·CSV·PNG는 실행 증빙입니다. 문서를 직접 작성하는 과제와 구분하세요.

## 5. 완료 확인
- [ ] 해당 TODO 완료 및 실제 필요한 실행을 확인했다.
- [ ] 파일/DB/모델 결과와 보고서의 수치·상태·실행 ID가 일치한다.
- [ ] 실제 사용 권한 및 review_required/미실행 사항을 표시했다.

`reports/Dry_Bean_인수인계서.md`에서 해당 교시의 근거를 확인하고 실제 결과를 기록합니다.
