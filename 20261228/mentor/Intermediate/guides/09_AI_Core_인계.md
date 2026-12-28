# 12월 28일의 내 잔차망을 12월 30일 AI Core에 연결하기

**완료 기준**　내 파일의 지문이 일치하고, 같은 콩 한 행에 대해 직접 호출과 API가 모두 `model = project`와 같은 품종·점수를 돌려주면 연결에 성공했습니다. 점수는 그 한 행에서 가장 큰 예측 확률입니다. 전체 시험 정확도는 Day06의 `residual_test.csv`에서 확인합니다.

## 12/28 · 8교시에 폴더 한 개 보관

1. Day06 v6에서 7교시 A/B 비교와 8교시의 `MyNet reload OK`까지 확인합니다. 기본 Dry Bean 데이터로 진행하세요.
2. `outputs/dry_bean/실행이름`을 엽니다. 본인이 설정한 `RUN_NAME`이 폴더 이름입니다. 예를 들어 기본값은 `run01`이며 강사 검증 예시는 `cuda01`입니다.
3. 아래 파일 세 개를 **같은 실행 폴더에 함께** 보관합니다. 가능하면 실행 폴더 전체를 복사하세요. 직접 만들었거나 수업에서 출처를 확인한 파일만 엽니다.

| 파일 | 확인할 내용 |
|---|---|
| `frozen.pt` | 첫 모델들과 함께 `project`에 잔차망 B의 구조 정보, 학습된 가중치와 배치 정규화 통계가 들어 있습니다. |
| `dry_bean.json` | 훈련 자료에서 가져온 통신 확인용 한 행입니다. 열 16개의 원래 측정값만 들어 있습니다. |
| `day30_manifest.json` | 두 파일의 SHA-256, 특성 순서, 품종 순서, 난이도를 대조합니다. 파일이 섞이면 실행을 멈춥니다. |

## 12/30 · 6교시 표 과제에서 내 모델 선택

Day08 연동 ZIP을 전부 풀어 `Day08/models`를 유지합니다. 강사는 `mentor`, 학생은 `mentee` 아래 자신의 난이도 폴더에서 터미널을 엽니다. 1~6교시 TODO를 먼저 완성하세요. `ai_core.py`에서 표 입력의 열 이름을 대조한 뒤 저장된 순서에 맞춰 한 행을 만듭니다.

아래 따옴표 안을 **내 실행 폴더의 실제 경로**로 바꿉니다. 공백과 한글이 있으면 따옴표를 유지하세요. `frozen.pt` 파일명은 붙이지 않습니다.

~~~bash
python connect_project.py "D:/Day06/mentee/basic/outputs/dry_bean/run01" --device cpu --save
python ai_core.py
python test_work.py 6
~~~

- NVIDIA CUDA 환경에서는 첫 명령의 `cpu`만 `cuda`로 바꾸세요. 이 설정은 잔차망 추론에만 적용됩니다. 학습을 다시 할 필요가 없습니다.
- 출력에서 `model`은 `project`, `architecture`는 `MyNet_B`, `blocks`는 2입니다. `width`가 16이면 `params`가 3,399이고 8이면 2,327입니다. `device`와 `level`도 확인합니다.
- `outputs/project_check.json`의 `table.sha256`이 `day30_manifest.json`의 `files` 안 `frozen.pt` 값과 같아야 합니다. `reversed_keys_match`가 true이면 열 이름의 도착 순서를 뒤집어도 같은 결과입니다.
- `--save`는 검사가 끝난 뒤 현재 난이도 폴더의 `day06.local.env`에 표 설정만 저장합니다. 경로를 옮기면 명령을 다시 실행하세요. 한 번만 확인하려면 `--save`를 생략합니다.

## 12/30 · 7~8교시 실제 호출과 원복

7교시 TODO를 마치고 같은 폴더에서 두 터미널을 엽니다. 이미 서버가 떠 있으면 종료 후 다시 시작합니다.

**터미널 A**에서 실행하고 서버 시작 메시지를 기다립니다.

~~~bash
python -m uvicorn existing_app:app --host 127.0.0.1 --port 8010
~~~

**터미널 B**에서 아래 명령을 차례대로 실행합니다. curl 명령은 Git Bash 기준입니다.

~~~bash
curl -s http://127.0.0.1:8010/ai-core/model-info
curl -s -H "Content-Type: application/json" --data-binary @outputs/project_request.json http://127.0.0.1:8010/ai-core/predict
python requests_demo.py
python agent_demo.py --via all --with-http
~~~

`model-info`의 `table`에서 같은 지문과 `project`를 확인합니다. 응답의 `label`과 `score`를 `outputs/project_check.json`의 `prediction`과 대조합니다. 같은 서버에서 사진과 전력 예측도 계속 사용할 수 있습니다. 터미널 A에서 Ctrl+C로 서버를 종료합니다. 8교시 TODO까지 마치면 `python test_work.py 8`로 오류 입력, 모델 교체와 원복도 점검합니다.

## 실행이 막히면

| 증상 | 확인 순서 |
|---|---|
| `ml` 또는 `dnn`이 표시됨 | 기본 `selected`는 12/28의 ML·첫 DNN 비교에서 채택한 모델입니다. `--save`를 붙이고 같은 난이도에서 서버를 다시 시작하세요. 터미널에 직접 지정한 환경 변수가 있으면 먼저 해제합니다. |
| `project가 없습니다` | Day08 기본 예시 또는 예전 Day06 파일일 수 있습니다. Day06 v6에서 직접 만든 실행 폴더를 다시 지정하세요. |
| 지문 오류 또는 열 오류 | 세 파일을 같은 실행에서 다시 복사합니다. `AspectRation` 철자도 원문 그대로 사용합니다. 요청에는 정답 열과 미리 표준화한 값을 넣지 않습니다. |
| CUDA 사용 불가 | 같은 경로에 `--device cpu --save`를 지정해 다시 연결합니다. |
| `run4`가 미완성 | 5교시를 마치세요. 전력 모델만 예시로 쓸 때는 `.env`에서 `POWER_DIR=weights`로 지정합니다. |
| 이전 설정으로 돌아가기 | `day06.local.env`의 파일명을 `day06.local.env.off`로 바꾸고 서버를 다시 시작합니다. 기본 예시를 쓰려면 `.env`의 표 경로 두 개를 비우고 `TABLE_MODEL=selected`로 설정하세요. |

설정 우선순위는 터미널 환경 변수 → `day06.local.env` → `.env` → 배포 기본값입니다. 수동으로 연결하려면 `TABLE_MODEL=project`, `TABLE_PT`에 `frozen.pt` 전체 경로, `TABLE_JSON`은 빈 값, `PROJECT_DEVICE=cpu` 또는 `cuda`를 사용합니다. 수업용 자료이며 운영 학습 승인 여부는 그대로 유지합니다.

## 강사용 · 왜 같은 결과가 나오는가

- **구조와 숫자를 함께 복원합니다.** 열 16개를 32개 특징으로 바꿉니다. 독립된 블록 두 개가 각각 32개 특징을 안쪽 너비로 줄였다가 32개로 복원합니다. 입력 `x`에 수정량 `Δ`를 더한 뒤 ReLU를 적용합니다. 마지막 층은 32 → 16 → 7로 품종별 점수를 냅니다. A와 B의 가중치 모양이 같아도 덧셈이 생략되면 결과가 달라지므로 복원 시 B의 연결을 명시합니다.
- **서로 다른 선택을 구별합니다.** `selected`는 ML과 1차 DNN의 비교 결과입니다. `project`는 수업에서 미리 정한 B와 대표 시드입니다. 채택 결과를 덮어쓰지 않습니다. Day06 파일의 맨 위 `state`는 1차 DNN이고 잔차망은 `project.state`입니다.
- **전처리도 모델의 일부입니다.** 16개 값은 저장된 열 순서대로 배열합니다. 1차 DNN의 `config.scaled`와 무관하게 B는 훈련 집합의 평균과 표준편차로 한 번 표준화합니다. Day06과 같이 원래 측정값을 float64로 계산한 후 float32로 변환합니다. 요청 한 행에서 평균을 새로 계산하면 훈련 때의 기준을 잃습니다.
- **학습을 멈추고 추론합니다.** `strict=True`가 누락된 층과 잘못된 크기를 잡습니다. `eval()`은 Dropout을 끄고 BatchNorm의 저장 통계를 사용합니다. `inference_mode()`는 미분 기록을 끕니다. 장치만 바꾸면 작은 반올림 차이가 생길 수 있습니다.
- **근거를 구분합니다.** 같은 지문은 같은 파일을 받았다는 근거이고, 같은 요청의 예측 일치는 호출 경로를 확인하는 검사입니다. 시험 집합의 성능은 별도로 기록합니다. SHA-256만으로 발신자의 신원까지 확인할 수는 없습니다.

