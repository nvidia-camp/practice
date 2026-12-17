# 8교시 · 통합 실행과 재현성

강의자료 66~74쪽　·　03_advanced

앞에서 완성한 함수를 같은 원천에 다시 적용합니다. 6교시 가공본과 비교한 뒤 통합 실행을 한 번 더 수행합니다.

**수업 진행**　개념 15분 · 구현과 확인 20분 · 문서 작성 15분을 기준으로 합니다.

## 1. 정답 코드와 설명 순서

각 파일의 해설 번호 아래에 목적, 구현 방법, 확인 기준을 단계별로 적었습니다. 표는 수강생에게 안내할 내용입니다.

| 번호 | 파일 | 수행할 작업 |
|---|---|---|
| 20261221-A-08-01 | `run_preprocessing.py` | 현재 입력과 규칙이 담긴 ctx, 이번 실행의 저장 폴더 out으로 4교시 clean_project를 호출하세요. 정제본 clean, 격리본 rejected, 동일값 후보 candidates 순서로 세 결과를 받으세요. |
| 20261221-A-08-02 | `run_preprocessing.py` | 5교시 merge_labels에 정제본 clean과 현재 규칙 ctx.schema를 전달하세요. 반환되는 결합 표를 merged에, 결합 건수와 상태를 담은 사전을 merge_report에 받으세요. |
| 20261221-A-08-03 | `run_preprocessing.py` | 6교시에서 읽은 previous와 통합 실행의 processed를 행·열 순서와 값까지 비교하세요. 자료형 차이는 허용하며 상대 허용오차 1e-9, 절대 허용오차 1e-10을 적용하세요. 다르면 AssertionError로 중단하세요. |
| 20261221-A-08-04 | `run_preprocessing.py` | out 아래 하위 폴더까지 모든 일반 파일을 수집하세요. 루트의 preprocessing_manifest.json 자체는 제외하세요. out 기준 상대 경로를 슬래시 형식의 키로, sha256 함수로 구한 해시를 값으로 묶어 manifest의 files에 저장하세요. |
| 20261221-A-08-05 | `bean_transfer.py` | processed는 sample_id, 16개 측정값, Class 순서의 표입니다. schema의 numeric 목록을 읽어 열 이름과 순서를 정하세요. 모든 행에서 해당 열만 같은 순서로 선택한 독립적인 DataFrame을 반환합니다. 원본과 전달 CSV는 그대로 두세요. |

## 2. 실행과 결과 확인

`03_advanced` 폴더에서 실행합니다. 첫 명령은 8교시까지 남은 미구현 위치와 문법 오류를 확인합니다.

```bash
python check_progress.py --through 8
python 08_preprocessing_pipeline/run_preprocessing.py --compare-previous
python 08_preprocessing_pipeline/verify_outputs.py --require-comparison
python 08_preprocessing_pipeline/run_preprocessing.py --compare-previous
python 08_preprocessing_pipeline/verify_outputs.py --require-comparison
```

위 네 명령을 차례로 실행합니다. 두 기록에서 `files`의 `processed.csv` 해시를 대조하세요. 실패하면 터미널에 표시된 실행 폴더의 `preprocessing_manifest.json`에서 `stage`와 `error`를 읽습니다. 실패 증빙만 조사할 때는 `python 08_preprocessing_pipeline/verify_outputs.py --evidence-only`를 사용합니다. 이 명령은 수업 완료 확인에 사용할 수 없습니다.

**기본 실습의 확인 기준**　두 실행은 서로 다른 폴더에 저장됩니다. 각 실행의 stage는 completed, previous_stage_comparison은 pass, status는 review_required, approved는 false입니다.

실행별 `outputs/preprocess_…/`에서 다음 파일을 확인합니다.

`processed.csv`, `cleaned.csv`, `rejected_rows.csv`, `duplicate_candidates.csv`, `quality_report.json`, `validation_results.csv`, `preprocessing_manifest.json`, `figures/preprocessing_comparison.png` (실행 성공·검토용 결과 기준)

기본 실습에서 해당 교시까지의 Iris와 Dry Bean 결과를 점검합니다.

**Dry Bean**　`outputs/dry_bean/latest.json`의 `folder`가 가리키는 폴더에서 `drybean/processed.csv` 13,611행 × 18열과 `handoff.json`의 해시를 대조합니다. 12/23에는 이 폴더 전체를 검토용으로 넘기세요. `Dry_Bean_인계.md`에 복사 위치와 오프라인 명령이 있습니다.

`reports/Dry_Bean_검토기록.md`의 8교시 항목을 확인합니다.

```bash
python dry_bean.py handoff
python dry_bean.py verify
python check_submission.py --through 8
```

**수업 질문**　두 번 실행한 기록 파일도 바이트 단위로 같아야 하나요?

실행 ID와 시각이 달라집니다. 각 기록 안의 files에서 processed.csv의 SHA-256이 같은지 확인합니다. 기본 실습은 기록 파일 자체를 제외하고 13개 파일을 대조합니다.

## 3. 필수 문서 작성

**Word 직접 작성**　 `reports/preprocessing_report.docx`에 실제 통합 실행의 전후 shape, 격리 건수, 규칙, 해시 및 재실행 비교, 문제와 후속 조치를 기록하고 `preprocess_<실행ID>/figures/preprocessing_comparison.png`를 삽입합니다. `reports/dataset_specification.docx`에 최종 파일·버전·필드·Feature/ID/라벨 구분, 사용 제한과 승인 상태를 작성합니다. 모든 문서 및 실제 실행 파일을 함께 제출합니다.

강사용 `reports/`에는 작성 예시가 있습니다. 수강생은 자신의 실행 결과를 근거로 같은 이름의 양식을 완성합니다.

## 4. 완료 기준

- [ ] 해당 교시의 과제와 대표 명령 확인
- [ ] 자동 생성 파일의 실제 수치와 그래프 대조
- [ ] 문서에 판정 근거와 미확인 항목 기록
- [ ] 두 실행의 가공본 해시 대조 및 9종 문서와 검토 기록 확인
- [ ] 기본 프로젝트에서 `python -m unittest discover -s tests -v`로 전체 테스트 실행
