# Day 07　Advanced · 잔차 블록 세 개를 쌓은 CNN

[시작하기](00_시작하기.md)　/　[자료와 환경](guides/00_자료준비.md)　/　[구조도](모델_구조.html)　/　[결과 보고](reports/실험결과보고서.md)

다른 난이도 없이 이 폴더만 사용합니다. 총 34개 구현 지점입니다. 각 파일에서 `# TODO`를 찾으세요. 입력, 할 일, 확인을 읽고 바로 아래 `raise NotImplementedError(...)` 줄만 본인 코드로 바꿉니다. 필요한 경우 여러 줄로 쓰고 같은 들여쓰기를 유지합니다. 주석은 남겨도 됩니다.

| 교시 | 강의 쪽 | 안내서 | 코드 | TODO |
|---|---|---|---|---:|
| 1 | 1~12 | [사진에서 색과 축 읽기](guides/01_사진과_배치.md) | `s01_image.py` | 3 |
| 2 | 13~23 | [필터와 출력 한 칸 검산](guides/02_합성곱_검산.md) | `s02_conv.py` | 2 |
| 3 | 24~32 | [특징을 모아 점수로 바꾸기](guides/03_특징과_분류기.md) | `s03_features.py` | 3 |
| 4 | 33~43 | [잔차 블록 세 개를 쌓은 CNN 구성](guides/04_CNN_직접설계.md) | `s04_model.py` | 3 |
| 5 | 44~52 | [내 모델의 학습 곡선 확인](guides/05_GPU_학습.md) | `s05_train.py` | 5 |
| 6 | 53~61 | [ResNet18 분류기만 학습](guides/06_전이학습.md) | `s06_head.py` | 4 |
| 7 | 62~71 | [마지막 묶음과 전체 본체 조정 및 MyCNN 설계](guides/07_미세조정.md) | `s07_finetune.py` · `my_cnn.py` | 10 |
| 8 | 72~79 | [검증으로 선택하고 한 번만 시험](guides/08_복원과_평가.md) | `s08_evaluate.py` | 4 |

## 실행 목록

구현을 마친 교시의 명령만 한 줄씩 실행합니다. 1~4교시를 이어서 다시 볼 때는 `python vision.py probe --image chelsea.png`를 사용하세요.

```bash
# 1교시
python s01_image.py
# 2교시
python s02_conv.py
# 3교시
python s03_features.py
# 4교시
python s04_model.py
# 5교시
python vision.py check
python vision.py advanced
# 6교시
python vision.py weights
python vision.py head
# 7교시
python check_tasks.py 7
python vision.py design
python vision.py last
python vision.py all
python vision.py project
# 8교시
python vision.py compare
```

8교시에 `compare`가 첫 CNN과 ResNet18 후보 중 어떤 실행을 채택했는지 확인합니다. 직접 만든 MyCNN은 같은 시험 절차에서 별도로 평가합니다. 터미널에 표시된 `python vision.py test --run ...` 명령에서 이름을 다시 확인한 뒤 한 번만 채점합니다. 경로를 바꿨다면 모든 실험에서 `--root`와 `--out`을 동일하게 지정합니다. MyCNN에 별도 실행 이름을 붙였다면 `compare`와 `test`에 `--project-run 실행이름`을 추가하세요.

## 어디를 수정할까요?

- `s01`~`s04`는 사진 관찰과 모델 설계, `s05`~`s08`은 학습·전이·평가 함수입니다. 7교시에는 `my_cnn.py`도 작성합니다. 강의의 코드 화면은 개념 설명용 발췌입니다. 직접 수정할 위치는 교시별 파일의 문항 번호로 찾습니다.
- `vision.py`는 명령을 받아 교시와 옵션을 선택합니다. `course.py`에는 이 폴더의 전략만 있습니다. `../../common/support.py`가 사진, 가중치, 평가와 그래프를 처리하고 `../../common/engine.py`가 학습 순서와 복원을 관리합니다.
- `check_tasks.py`는 문법과 미완성 표시만 찾습니다. 실제 실행의 수치와 그림을 확인해야 구현이 맞는지 알 수 있습니다.

## 제출과 보관

☐ `reports/관찰기록.md` 4줄과 `reports/실험결과보고서.md` 한 장을 작성합니다.  
☐ 각 실행의 `history.csv`와 `curves.png`, 첫 CNN과 MyCNN의 `first_step.json`, 전이학습의 `freeze.json`, `runs/comparison.csv`와 `selection.json`을 남깁니다.  
☐ 채택 모델과 MyCNN 각각의 `best.pt`, `config.json`, `test.json`, `confusion.csv`, `class_metrics.csv`를 보관합니다. 원본 이미지나 개인 경로를 외부 보고서에 넣지 않습니다.

`quick_checks.py`는 5교시의 손실과 실제 갱신, 8교시의 후보 선택과 혼동행렬을 예시로 확인합니다. `check_tasks.py`의 문법 검사를 통과하더라도 실제 실행 결과를 확인하세요.


## 12/30 연결 준비

[인계 파일과 호출 방법](guides/09_AI_Core_인계.md) · [자료 검토와 실행 환경](guides/00_자료준비.md)

`test`에 성공하면 채택 모델은 `runs/day30`, MyCNN은 `runs/day30_project`에 저장됩니다. 각 폴더의 `best.pt`, `chelsea.png`, `image_manifest.json` 세 파일을 함께 보관합니다. 12/30용 파일 복사만 다시 하려면 `python vision.py handoff`를 사용합니다.
