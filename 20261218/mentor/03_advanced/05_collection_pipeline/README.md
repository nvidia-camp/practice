# Advanced · 강사용

교시 폴더에서 Git Bash를 열었다면 `cd ..`로 `03_advanced`에 먼저 이동하세요. 아래 명령은 모두 난이도 폴더 기준입니다.

번호를 검색하면 정답과 구현 이유, 주요 인자, 확인할 결과가 나옵니다. BEGIN과 END 안이 수강생이 작성할 부분입니다.

## 5교시 · 수집 통합과 결과 검증

강의 58~66쪽 · 실습 35분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-A-05-01 | `05_collection_pipeline/collector.py` | 소스별 요청과 해석 함수를 공통 수집기에 연결하기 |
| 필수 | 20261218-A-05-02 | `05_collection_pipeline/run_collection.py` | 날씨와 지진의 처리 기록을 차례로 누적하기 |
| 필수 | 20261218-A-05-03 | `05_collection_pipeline/run_collection.py` | 수집 기록을 실행별 Manifest로 저장하기 |
| 필수 | 20261218-A-05-04 | `common/utils/validation.py` | 원천 파일 내용과 기록된 SHA-256 비교하기 |

**공통 폴더**　20261218-A-05-01~20261218-A-05-03에 이어 20261218-A-05-04도 작성합니다. 실행 후 integrity_checks.json에서 소스별 무결성을 확인합니다.

### 필수 실행

5교시 검사는 재사용하는 3·4교시 필수 구간도 함께 점검합니다.

```bash
python check.py 5
```

```bash
python 05_collection_pipeline/run_collection.py --mode reuse
python 05_collection_pipeline/verify_outputs.py
```

`reuse`는 앞서 실행한 개별 API 원천을 SHA-256 검증 후 재사용하므로 불필요한 재요청이 없습니다. `--mode live`는 새 요청, `--mode snapshot`은 강사가 실제로 확보한 Snapshot, `--mode offline`은 외부 요청 없이 HTML/Iris를 검사합니다. 승인된 USGS HTML은 `--html usgs`로 선택합니다.
`05_collection_pipeline/outputs/collection_*/collection_manifest.json`, `run_summary.json`, `catalog_evidence.csv`에서 실제 상태와 경로를 확인합니다. 부분 성공은 partial로 남깁니다. `verify_outputs.py` PASS는 파일 구조/무결성 통과이지 외부 API 수집 성공을 의미하지 않습니다.

`python check.py 5`는 새 요청 경로도 모의로 검사합니다. 실제 reuse에서는 3교시 기록을 사용합니다. 앞 두 소스가 not_run이고 웹과 Iris만 success이면 전체 상태는 partial입니다. 실제 데이터와 실패 원인을 `reports/collection_report.md`와 카탈로그에 기록하세요. 마지막에 `python check.py`로 다섯 교시를 점검하세요.

### 강사 확인 포인트

reuse로 재호출을 피합니다. 해시 검사가 통과해도 전체 상태가 partial이 될 수 있는 이유를 네 기록과 함께 설명하게 합니다.

직접 확보한 원천과 HTML을 선택하려면 `python 05_collection_pipeline/run_collection.py --mode reuse --dataset-id 실제파일ID --html own --html-id 실제HTML_ID`를 사용합니다. ID는 등록한 값으로 바꾸세요.

[전체 순서와 제출 문서](../README.md)

### 12/21에 넘길 파일 구분

이번 파이프라인은 날씨·지진·HTML·Iris 네 출처를 검증합니다. Dry Bean은 2교시에 확인한 원본과 `inspection.json`을 별도로 보관합니다. 수집 결과보고서에서도 두 검증 범위를 구분하고 5교시 Manifest에 Dry Bean을 임의로 추가하지 마세요.
