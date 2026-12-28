# Dry Bean · 12/28에 넘길 정형 분류 후보

이 폴더의 네 파일을 함께 유지합니다. `day28_manifest.json`에서 `mode`가 `live_review`인지 `offline_preview`인지 확인하세요. 전자는 실제 DB·임베딩 검증을 거친 결과이고 후자는 파일 기반 예행연습입니다. 둘 다 검토 단계이며 `training_approved=false`입니다. 담당자가 이용 조건, 중복 처리와 정답 열을 검토한 뒤 수업용 사본을 사용하세요.

## 데이터가 어떻게 바뀌었나요?

- 12/18 원본은 13,611행 × 17열입니다. 12/21에는 원본 순서대로 `sample_id`를 붙였습니다. 엑셀의 실제 행 번호는 이 번호보다 1 큽니다.
- 12/23에는 18열 전체를 `structured_records`로 매핑합니다. 격리·삭제한 행은 없습니다. 숫자 측정값 16개가 완전히 같은 경우에만 품종도 일치하는지 대조했습니다. 서로 다른 정답이 발견되면 생성을 중단합니다.
- 12/28 후보 사본에는 같은 쌍에서 가장 작은 `sample_id` 한 건씩만 남깁니다. `duplicate_pairs.csv`에서 유지·제외한 68쌍을 확인하세요. 이는 분할 간 동일값 유입을 막기 위한 교육용 정책입니다. 실제로 같은 콩이었다는 사실은 확인되지 않았습니다.
- `dry_bean.csv`에는 13,543행과 측정값 16열, 정답 `target`이 있습니다. `Class`를 `target`으로 바꾸고 식별자는 뺐습니다. `AspectRation`은 원문 철자입니다. XLSX의 수치 정밀도를 유지하고 UTF-8 BOM과 LF로 저장합니다.

## 12/28 실습 사본에 연결하기

1. `day28_manifest.json`의 `files`와 파일을 대조합니다. Git Bash에서 이 폴더를 열고 `sha256sum dry_bean.csv`를 실행하세요. 예상 SHA-256은 `af60566fc5a311f15a3367484232f60efae463cff688e25faf7f3a99a3b14f89`입니다.
2. 12/28에 선택한 난이도 폴더의 `data/custom/`에 CSV를 복사하고 `config.py`에서 아래 항목을 확인합니다. 원래 설정은 따로 보존합니다.

```python
DATA_PATH = "data/custom/dry_bean.csv"
TARGET_COLUMN = "target"
EXCLUDE_COLUMNS = []
ENCODING = "utf-8-sig"
TASK_TYPE = "classification"
```

3. 해당 수업의 앞 단계 과제를 마친 뒤 난이도 폴더에서 `python s04_data.py`, `python s05_model.py`를 실행합니다. 입력 16개와 품종 7개를 확인하세요. 표준화 통계는 훈련 세트에서만 계산합니다. `duplicate_pairs.csv`와 메타데이터를 모델 입력에 병합하지 않습니다. E5 벡터는 문서 검색용입니다.

## 출처와 변경 이력

Murat KOKLU, Ilker Ali OZKAN (2020), Dry Bean Dataset, UCI Machine Learning Repository. [원본](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset) · [DOI](https://doi.org/10.24432/C50S4B) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 위 변경 내역과 출처를 사본에도 유지합니다.
