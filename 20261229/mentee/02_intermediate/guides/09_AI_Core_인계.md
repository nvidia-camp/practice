# 12/29에 만든 잔차 CNN을 12/30 AI Core에서 호출하기

## 12/29 · 8교시 종료 전에

모델을 두 가지 목적으로 저장합니다. 시험 사진을 보기 전에 각각의 검증 손실이 가장 낮은 회차를 고정합니다. 시험은 두 경로의 복원이 모두 확인된 뒤 한 절차에서 한 번만 진행합니다. 시험 성적에 따라 채택을 번복하지 않습니다.

| 가져갈 폴더 | 들어 있는 모델 | 12/30의 목적 |
|---|---|---|
| **runs/day30_project** | 7교시에 직접 구현한 MyCNN | 내 코드로 학습한 CNN을 실제로 호출합니다. |
| runs/day30 | 첫 CNN과 ResNet18 후보 중 검증 Macro F1로 채택한 모델 | 선정 결과를 재현합니다. 동점이면 검증 손실이 낮은 후보를 고릅니다. |

각 폴더의 `best.pt`, `chelsea.png`, `image_manifest.json` 세 파일을 함께 보관합니다. 파일을 섞으면 지문 확인에서 중단됩니다. 평가가 완료된 뒤 인계만 실패했다면 `python vision.py handoff`로 다시 만듭니다. 경로를 바꾸었다면 runs 대신 본인의 DAY07_OUT 위치를 사용합니다.

- best.pt에는 구조 정보, 클래스 순서, 최저 손실 회차, 가중치와 배치 정규화 통계가 있습니다.
- 명세는 가중치와 사진의 SHA-256, 평가 변환, 자료 지문, 사진 한 장의 기준 예측을 담습니다. 직접 만들거나 신뢰할 수 있는 수업 파일만 여세요.
- Chelsea는 통신 확인용 고양이 사진입니다. 직접 학습한 모델은 다른 동물로 예측할 수도 있습니다. 같은 파일과 입력의 예측이 재현되는지 확인합니다. 성능은 시험 400장의 결과로 판단합니다.

## 12/30 · Day08의 6교시

**Day08 연동본**의 `Day08/mentee/02_Intermediate` 폴더에서 1~6교시 실습을 마칩니다. 같은 폴더의 Git Bash에서 따옴표 안 경로를 실제 폴더로 변경합니다. GPU가 있는 경우 cpu를 cuda로 바꿀 수 있습니다.

~~~bash
python connect_cnn.py "D:/day07/mentee/02_intermediate/runs/day30_project" --device cpu --save
python ai_core.py
python test_work.py 6
~~~

1. `outputs/cnn_check.json`에서 `image.model`이 `project`, `image.architecture`가 `MyCNN_v4`, `image.blocks`가 2인지 확인합니다.
2. image.sha256은 내 image_manifest.json의 files 안 best.pt 값과 같아야 합니다. width 16은 47,578개, width 24는 105,922개입니다. 동물 10종 기준입니다.
3. prediction의 label과 score를 day07과 대조합니다. 같은 라벨과 점수 차이 0.0001 이내면 통신 검산을 통과합니다. `prediction.task`가 `image`인지, `passed`가 `true`인지도 봅니다. API 요청 파일은 `outputs/cnn_request.json`입니다. 표 모델의 project와 구별합니다.
4. 직접 실행할 때의 `--save`는 검산 후 day07.local.env에 이미지 경로와 추론 장치를 기록합니다. 기존 `.env`와 별도로 저장한 표 설정(있는 경우 `day06.local.env`)은 유지됩니다. 개인 환경 설정은 다른 팀에 배포하지 않습니다.

## 7~8교시 · 로컬 서비스 호출

7교시 구현을 마칩니다. 첫 번째 터미널에서 서버를 실행하고 같은 난이도 폴더의 두 번째 터미널에서 호출합니다. 설정을 바꾼 서버는 다시 시작합니다.

~~~bash
python -m uvicorn existing_app:app --host 127.0.0.1 --port 8010
~~~

~~~bash
curl -s http://127.0.0.1:8010/ai-core/model-info
curl -s -H "Content-Type: application/json" --data-binary @outputs/cnn_request.json http://127.0.0.1:8010/ai-core/predict
python requests_demo.py
python agent_demo.py --via all --with-http
~~~

직접 호출·HTTP·LangChain 도구·로컬 MCP에서 같은 사진의 응답이 일치하는지 확인합니다. 8교시까지 마치면 `python test_work.py 8`을 실행합니다. 서버 종료는 Ctrl+C입니다.

**채택 모델도 확인하려면** 다른 폴더로 아래 명령을 실행합니다. --save를 생략하면 이번 확인에만 적용됩니다. outputs의 검산 기록은 마지막 호출 결과이므로 제출 전 내 모델로 다시 확인합니다.

~~~bash
python connect_cnn.py "D:/day07/mentee/02_intermediate/runs/day30" --selected --device cpu
~~~

**원복과 오류 해결**　터미널 변수가 제일 먼저 적용됩니다. Git Bash에서 `unset IMAGE_PT IMAGE_FILE IMAGE_DEVICE`로 지운 다음 경로를 다시 확인하세요. day07.local.env를 day07.local.env.off로 바꾸고 .env의 이미지 경로를 비우면 공통 예시로 돌아갑니다. runs/day30_project 폴더 자체를 지정하며 파일명은 붙이지 않습니다. 5교시 run4가 미완성이면 먼저 마치거나 시연용으로 POWER_DIR=weights를 지정합니다.


## 역할별 확인 항목

| 담당 | 확인할 부분 |
|---|---|
| Data Engineer | 사진의 출처, 분할, 클래스 순서, 중복과 파일 지문 |
| AI Engineer | 검증 기준, 최종 모델, 클래스와 전처리 정보 |
| Infra Engineer | 실행 환경, 모델 경로, 서비스 시작과 예측 재현 |
| Agent Engineer | 직접 호출 또는 FastAPI의 /ai-core/predict, LangChain classify_photo, MCP 입력과 결과 연결 |

FastAPI 본문은 task=image와 image_b64를 받습니다. image_b64는 JPEG 또는 PNG의 원본 바이트를 Base64 인코딩한 값입니다. 이미지 분류가 필요한 기존 호출 지점에는 이 규약으로 연결합니다. 자유 서술이 필요한 업무에서는 분류 결과를 언어 모델에 전달할 수 있습니다.
