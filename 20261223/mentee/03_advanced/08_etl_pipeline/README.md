# 8교시 · 통합 ETL 프로젝트
강의자료 v3 69~77p (실습 안내 77p) · 03_advanced

## 1. 무엇을 하는가
1~7교시 모듈을 그대로 호출하여 통합 실행합니다. 실패/오프라인에서는 최종 후보 Export를 하지 않습니다.


**준비**　앞선 교시의 과제와 품질 근거 준비

**결과 해석**　Iris의 main과 검증을 먼저 마친 뒤 Dry Bean의 main과 검증을 이어서 실행합니다. 원본 13,611행과 학습 후보 13,543행의 차이를 duplicate_pairs.csv로 설명합니다.

**자주 틀리는 부분**　최신 실행이 실패했다면 해당 etl_report.json부터 확인하세요. 두 설정의 검증 순서를 섞지 마세요. 파일만 검사한 결과에 실제 DB 적재 성공을 표시하지 않습니다.

## 2. 코딩 실습

아래 번호의 TODO를 찾아 지시문을 읽고, 같은 번호의 BEGIN과 END 사이만 구현합니다.

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-08-01 | `08_etl_pipeline/pipeline.py` | 앞서 완성한 관계형 Loader 호출 · loader.load_relational에 conn, rows, 설정의 level을 순서대로 주고 반환값을 rel에 담으세요. |
| 20261223-A-08-02 | `08_etl_pipeline/pipeline.py` | 실제 모델과 앞 교시 Vector Loader 연결 · vec.load_embeddings에 conn, rows, model, contract, key와 설정의 batch_size를 주고 반환값을 embedding에 담으세요. |
| 20261223-A-08-03 | `08_etl_pipeline/pipeline.py` | 최종 전달 파일을 Manifest와 다시 대조 · check_hashes로 folder의 실제 파일과 m의 files 목록을 다시 대조하세요. |
| 20261223-A-08-04 | `08_etl_pipeline/bean_export.py` | 학습용 사본의 머리글 작성 · fields의 순서를 유지한 새 목록 맨 뒤에 target을 추가해 반환하세요. 입력 목록은 수정하지 마세요. |


```bash
python check_progress.py --through 8
```

**기본 과제**　선택한 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python 08_etl_pipeline/main.py --confirm-use-rights
python 08_etl_pipeline/verify_outputs.py --confirm-use-rights
```

**Dry Bean 연계**　같은 난이도 폴더에서 아래 명령도 실행합니다.

```bash
python 08_etl_pipeline/main.py --config project.drybean.json --confirm-use-rights
python 08_etl_pipeline/verify_outputs.py --config project.drybean.json --confirm-use-rights
```

**실환경이 준비되지 않은 경우**　현재 입력을 파일로 확인합니다. DB 적재와 임베딩은 수행하지 않습니다.

```bash
python day04_demo.py run --offline --config project.drybean.json
```

## 3. 자동 산출물
해당 교시 폴더의 `outputs/etl_<실행ID>/`의 `etl_report.json`, 모든 단계 실제 증빙, quality_report.json, export_review/ (전체 기술 검사 통과 시만). 실제 실행 단계에 해당하는 파일만 생성됩니다. `latest_attempt.json`에서 가장 최근 시도의 상태를 확인하세요.

## 4. 문서 작성
reports/dataset_handover.docx — 전달 위치·버전·입력·DB/모델·미검증·승인 담당자/후속조치. 7교시 보고서는 변경분만 갱신.
자동 생성 JSON·CSV·PNG는 실행 증빙입니다. 문서를 직접 작성하는 과제와 구분하세요.

## 5. 완료 확인
- [ ] 해당 TODO 완료 및 실제 필요한 실행을 확인했다.
- [ ] 파일/DB/모델 결과와 보고서의 수치·상태·실행 ID가 일치한다.
- [ ] 실제 사용 권한 및 review_required/미실행 사항을 표시했다.

## 8교시 검증과 전달

**실제 DB를 사용하는 수업**에서는 8교시의 Iris 실행과 검증을 먼저 끝낸 뒤 Dry Bean 실행과 검증을 연달아 진행합니다. 두 설정은 같은 교시의 최근 시도 기록을 갱신합니다. `08_etl_pipeline/outputs/latest_attempt.json`의 `folder`로 이동해 `etl_report.json`에서 `status=completed`, `quality.technical_complete=true`, `replay.passed=true`를 확인하세요.

실행 폴더의 `export_review/mapped_records.jsonl`은 13,611행입니다. `export_review/day28/` 아래의 CSV 두 개, JSON 명세, README를 모두 넘깁니다. `data/Dry_Bean_인계.md`에 12/28 복사 위치와 설정이 있습니다.

**파일 기반 예행연습**은 DB 또는 E5가 준비되지 않은 경우에 사용합니다. 1교시 인계본 수신과 필요한 과제를 완료한 뒤 실행하세요.

```bash
python day04_demo.py run --offline --config project.drybean.json
python dry_bean.py preview
python dry_bean.py verify
```

`outputs/dry_bean_preview/latest.json`의 실행 폴더에 별도 `day28/`이 생깁니다. 이 사본에는 `mode=offline_preview`를 기록합니다. `dry_bean.py verify`는 이 예행연습의 파일 검사입니다. 실환경 결과는 `08_etl_pipeline/verify_outputs.py`로 확인합니다. DB와 E5를 실행하지 않은 경우 해당 단계는 `not_run`입니다.

두 방식 모두 `review_required`와 `training_approved=false`를 유지합니다. `reports/Dry_Bean_인수인계서.md`에서 실제 실행, 승인 여부와 후속 조치를 구분하세요.

`reports/Dry_Bean_인수인계서.md`에서 해당 교시의 근거를 확인하고 실제 결과를 기록합니다.
