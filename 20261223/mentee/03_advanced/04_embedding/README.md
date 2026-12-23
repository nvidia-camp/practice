# 4교시 · E5 Embedding
강의자료 v3 33~41p (실습 안내 41p) · 03_advanced

## 1. 무엇을 하는가
실제 문서 Chunk 최대 2개를 먼저 인코딩합니다. CPU, 384차원, finite/Norm 검사.


**준비**　문서·청크 매핑과 E5 캐시 준비

**결과 해석**　청크 본문은 passage, 검색어는 query 접두어를 사용합니다. 입력 n건이 n × 384 벡터인지 확인합니다. Dry Bean 숫자는 E5에 전달하지 않습니다.

**자주 틀리는 부분**　캐시가 없으면 같은 Windows 계정에서 사전 준비를 다시 합니다. 토큰 초과 시 몰래 잘라내지 말고 12/22 분할 기준을 확인합니다.

## 2. 코딩 실습

아래 번호의 TODO를 찾아 지시문을 읽고, 같은 번호의 BEGIN과 END 사이만 구현합니다.

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-04-01 | `04_embedding/embedding.py` | 문서/질의 접두어 붙이기 · 각 texts 항목 앞에 prefix를 한 번 붙여 순서대로 inputs 목록을 만드세요. |
| 20261223-A-04-02 | `04_embedding/embedding.py` | 실제 Encoder 호출 및 float32 변환 · model.encode에 inputs, batch_size와 정규화 옵션을 주고 진행 표시를 끄세요. 반환값을 NumPy float32 배열 x로 바꾸세요. |
| 20261223-A-04-03 | `04_embedding/embedding.py` | 각 벡터의 L2 길이 계산 · x에서 각각의 행별 L2 길이를 계산해 1차원 배열 norms에 담으세요. |
| 20261223-A-04-04 | `04_embedding/embedding.py` | 자르지 않은 Token 길이 확인 · 접두어가 포함된 t를 model.tokenizer로 처리하세요. 특수 토큰은 포함하고 잘라내기는 끈 뒤 input_ids의 길이를 count에 넣으세요. |
| 20261223-A-04-05 | `04_embedding/embedding.py` | 실제 모델 계약의 안정적 Key 계산 · contract 전체를 digest 함수에 전달해 모델 식별자 key를 구하세요. |
| 20261223-A-04-06 | `04_embedding/embedding.py` | 캐시의 commit revision 검증 · re.fullmatch로 rev가 소문자 16진수 40자리인지 require로 확인하세요. |


```bash
python check_progress.py --through 4
```

**기본 과제**　선택한 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python day04_demo.py encode-preview --confirm-use-rights
```

**실환경이 준비되지 않은 경우**　현재 입력을 파일로 확인합니다. DB 적재와 임베딩은 수행하지 않습니다.

```bash
python day04_demo.py encode-preview --offline
```

## 3. 자동 산출물
해당 교시 폴더의 `outputs/etl_<실행ID>/`의 `etl_report.json`, embedding_preview.npy, embedding_preview.json, model_contract.json, figures/embedding_values.png. 실제 실행 단계에 해당하는 파일만 생성됩니다. `latest_attempt.json`에서 가장 최근 시도의 상태를 확인하세요.

## 4. 문서 작성
reports/embedding_specification.docx — model_id/revision, 차원, prefix, max tokens, normalization, batch_size, 실제 Shape/Norm. 실행 못하면 not_run.
자동 생성 JSON·CSV·PNG는 실행 증빙입니다. 문서를 직접 작성하는 과제와 구분하세요.

## 5. 완료 확인
- [ ] 해당 TODO 완료 및 실제 필요한 실행을 확인했다.
- [ ] 파일/DB/모델 결과와 보고서의 수치·상태·실행 ID가 일치한다.
- [ ] 실제 사용 권한 및 review_required/미실행 사항을 표시했다.
