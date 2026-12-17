# 6교시 · 파생 특성과 누수 예방

강의자료 49~56쪽　·　03_advanced

5교시 결합본으로 꽃잎 넓이의 대용값과 길이 대 폭의 비율을 추가합니다.

**수업 진행**　개념 20분 · 구현과 확인 20분 · 문서 작성 10분을 기준으로 합니다.

## 1. 정답 코드와 설명 순서

각 파일의 해설 번호 아래에 목적, 구현 방법, 확인 기준을 단계별로 적었습니다. 표는 수강생에게 안내할 내용입니다.

| 번호 | 파일 | 수행할 작업 |
|---|---|---|
| 20261221-A-06-01 | `make_features.py` | 스키마가 고른 입력 열 a와 b의 같은 행끼리 곱하세요. 원래 인덱스를 유지한 결과를 v에 담으세요. 열 이름을 직접 고정하지 마세요. |
| 20261221-A-06-02 | `make_features.py` | 분모 b의 어느 행에라도 0이 있으면 나누기 전에 ValueError로 중단하세요. 모두 통과하면 같은 행에서 a를 b로 나눈 값을 v에 담으세요. 분모를 임의로 바꾸지 마세요. |
| 20261221-A-06-03 | `make_features.py` | 각 연산으로 얻은 v의 전체 값을 새 열에 대입하기 전에 검사하세요. 결측이나 양·음의 무한대가 하나라도 있으면 ValueError로 중단하세요. |
| 20261221-A-06-04 | `compare_scaling.py` | Wine의 s에서 평균을 빼고 모집단 표준편차로 나눠 z에 담으세요. 원래 s와 아래 Min-Max 계산은 유지하세요. 결과는 분포 비교에만 사용합니다. |

## 2. 실행과 결과 확인

`03_advanced` 폴더에서 실행합니다. 첫 명령은 6교시까지 남은 미구현 위치와 문법 오류를 확인합니다.

```bash
python check_progress.py --through 6
python 06_feature_engineering/make_features.py
```

Wine의 표준화와 Min-Max 비교 그림, 단위 변환·라벨 인코딩 예시는 시연용입니다. 실제 학습에서는 훈련 집합으로 변환 기준을 결정합니다.

**기본 실습의 확인 기준**　가공본 150행 9열입니다. 첫 행의 두 특성은 약 0.28과 7입니다. sample_id는 식별자이고 target과 species는 라벨 정보입니다.

해당 교시의 `outputs/`에서 다음 파일을 확인합니다.

`features.csv`, `figures/feature_distribution.png`, `demonstration/figures/scaling_comparison.png`, `demonstration/unit_conversion_demo.csv`, `demonstration/label_encoding_demo.csv`

기본 실습에서 해당 교시까지의 Iris와 Dry Bean 결과를 점검합니다.

```bash
python check_submission.py --through 6
```

**수업 질문**　9개 열을 모두 모델 입력에 사용해도 될까요?

ID는 관측을 추적하는 키입니다. target이나 이를 이름으로 바꾼 species를 분류 입력에 넣으면 정답이 유출됩니다. 파생식의 자료형과 단위도 확인합니다.

**Dry Bean**　Dry Bean은 순서가 정해진 측정값 16개를 사용합니다. `sample_id`는 추적용, `Class`는 정답입니다. 12/28에 분할한 뒤 훈련 세트에서만 표준화 통계를 구합니다.

## 3. 필수 문서 작성

**Excel 직접 작성(생성 전/후)**　 `reports/feature_definition.xlsx`에 Feature 입력 필드·계산식·단위·조건·검증·사용 구분을 작성합니다. `reports/data_dictionary.xlsx`의 파생 필드와 ID/라벨 구분을 갱신하고 `reports/preprocessing_design.docx` Feature 항목도 갱신합니다. 실제 `features.csv` 및 PNG를 근거로 작성하며 학습용 전체 fit 금지. Feature가 없는 자율 데이터는 그 이유를 명시합니다.

강사용 `reports/`에는 작성 예시가 있습니다. 수강생은 자신의 실행 결과를 근거로 같은 이름의 양식을 완성합니다.

## 4. 완료 기준

- [ ] 해당 교시의 과제와 대표 명령 확인
- [ ] 자동 생성 파일의 실제 수치와 그래프 대조
- [ ] 문서에 판정 근거와 미확인 항목 기록
