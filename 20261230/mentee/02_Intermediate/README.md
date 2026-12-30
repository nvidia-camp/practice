# Day 08 · Intermediate · 수강생용

[실습 안내 열기](00_실습안내.html) · [교차 실습](교차실습.md) · [보고서 양식](실험결과보고서.md) · [참고 자료](참고자료.md)

## 1　수업 준비

ZIP을 전부 풉니다. Day08의 models 폴더는 그대로 두고 VS Code에서 `Day08/mentee/02_Intermediate`만 엽니다. 선택한 난이도에서 끝까지 진행합니다. 12/29에 torch와 torchvision을 함께 썼던 Python을 선택하고 새 Git Bash 터미널을 엽니다. 명령은 위에서부터 한 줄씩 실행합니다.

~~~bash
pwd
ls sequence.py ../../models/completed/table/ ../../models/completed/image/
python -c "import sys, torch, torchvision; print(sys.executable, torch.__version__, torchvision.__version__)"
python -m pip install -r requirements.txt
cp -n .env.example .env
python lab.py
python assets.py
~~~

- 첫 Python 점검이 실패하면 12/29의 가상환경을 선택하거나 [PyTorch 설치 안내](https://pytorch.org/get-started/locally/)에서 맞는 torch와 torchvision을 함께 설치하세요. GPU용 설치를 유지하기 위해 두 패키지는 requirements에서 분리했습니다. PIL은 Pillow로 설치합니다.
- API 키, 클라우드, 외부 추론 서버는 필요 없습니다. 공통 사진과 학습 가중치를 포함했습니다. 패키지 설치 후 기본 실습은 오프라인으로 진행할 수 있습니다.
- 동일한 설정은 터미널 환경 변수 → 업무별 `day06.local.env`·`day07.local.env` → `.env` → 기본값 순으로 적용합니다. DEVICE를 비우면 CUDA를 확인해 선택합니다. CPU로 고정하려면 `DEVICE=cpu`로 저장합니다. 설정을 바꿀 때 실행 중인 서버도 다시 시작하세요.
- `python lab.py`는 설치 버전과 과제 위치, `python assets.py`는 기준 입력과 가중치 지문을 점검합니다. 4교시 학습 중 run4가 생긴 뒤에는 5교시 평가를 마치고 다시 실행하세요.

## 2　이번 실습에서 연결할 자료

12월 28일의 MyNet_B와 12월 29일의 MyCNN_v4를 모든 난이도에 함께 제공합니다. 6교시에는 동봉 모델을 먼저 확인한 뒤 개인 모델을 연결할 수 있습니다. 7교시에는 과제 코드를 모두 완성한 다음 서버를 시작하세요.

| 날짜 | 입력 | 모델이 내놓는 값 | 확인할 근거 |
|---|---|---|---|
| 12/28 | Dry Bean 16개 특성, 원래 단위 | 7품종 중 label, score | MyNet_B · 열 순서, 7개 범주와 훈련 통계 |
| 12/29 | Chelsea 원본을 Base64로 전달 | 10종 중 label, score | MyCNN_v4 · image_manifest.json의 sample과 평가 변환 |
| 12/30 | 하루 간격의 전력 사용량 28개 | 다음 날 date, value, unit | run4/scores.json의 winner와 test.json |

표와 사진의 기준 입력은 호출 규약 점검용입니다. 전력 4,383일은 2006~2017년의 독립 자료입니다. 28일 창으로 바꾸면 훈련 3,259개, 검증 731개, 시험 365개가 됩니다. 시험은 하루 전까지의 실제값으로 다음 하루를 반복해서 예측합니다.

[모델 구조와 실측 결과](../../models/architecture.html)에서 두 잔차망의 입력과 출력을 먼저 확인하세요. 동봉 프로젝트는 `Day08/models/completed/table`과 `Day08/models/completed/image`에 있습니다. 6교시에는 `python connect_project.py --bundled --save`와 `python connect_cnn.py --bundled --save`로 다시 지정할 수 있습니다. 시연 중 Chelsea를 Lion으로 분류하는 것은 이 모델의 실제 오분류입니다. `head`로 교체한 결과와 비교하세요.

## 3　과제 진행

각 교시 안내에서 번호를 찾아 파일을 엽니다. TODO 주석의 입력과 할 일을 읽고 BEGIN과 END 사이의 raise Need(...) 한 줄을 같은 들여쓰기의 코드로 바꿉니다. 이전 교시까지 완료해야 다음 교시의 검사를 실행할 수 있습니다.

`20261230-B-01-01`은 12월 30일 Basic 1교시 첫 문항입니다. 각 번호의 주석은 남겨 두세요. 형식 검사에 통과했다면 실행 결과를 예상한 값과 비교합니다. `python test_work.py 1`부터 교시마다 마지막 숫자를 바꿉니다. 1~5교시는 시계열, 6교시는 이전 모델 복원, 7교시는 요청 경로, 8교시는 교체와 원복입니다.

| 교시 | 안내 | 필수 문항 | 강의 실습표 |
|---|---|---:|---:|
| 1 | [시계열 표본 만들기](guides/01_시계열_표본_만들기.md) | 3 | 13쪽 |
| 2 | [순환층과 은닉상태](guides/02_순환층과_은닉상태.md) | 3 | 22쪽 |
| 3 | [RNN과 LSTM 학습](guides/03_RNN과_LSTM_학습.md) | 4 | 33쪽 |
| 4 | [Transformer 비교 학습](guides/04_Transformer_비교_학습.md) | 3 | 46쪽 |
| 5 | [모델 선정과 최종 평가](guides/05_모델_선정과_최종_평가.md) | 4 | 54쪽 |
| 6 | [이전 모델 복원](guides/06_이전_모델_복원.md) | 4 | 64쪽 |
| 7 | [Agent 호출 경로 연결](guides/07_Agent_호출_경로_연결.md) | 4 | 75쪽 |
| 8 | [통합 검증과 모델 인계](guides/08_통합_검증과_모델_인계.md) | 4 | 84쪽 |
