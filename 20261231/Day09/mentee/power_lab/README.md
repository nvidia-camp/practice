# power_lab · 전력 예측 서버

Day08 Basic의 LSTM 가중치와 학습 통계로 다음 날 전력량을 계산합니다. CPU에서 실행하며 표·이미지 모델이나 LLM API 키는 필요 없습니다. 서버용 터미널과 실습용 터미널을 하나씩 엽니다.

## 터미널 A · 이 power_lab 폴더

PyTorch 2.6 이상이 있는 환경을 사용할 수 있습니다. 필요한 패키지는 처음 한 번만 설치합니다. 가중치 검사가 실패하면 압축 파일에서 `lstm.pt`를 다시 꺼냅니다.

~~~bash
python -m pip install -r requirements.txt
python -m uvicorn service:app --host 127.0.0.1 --port 8011
~~~

## 터미널 B · Day09의 선택한 난이도 폴더

`check.py`가 있는 난이도 폴더에서 사용하는 셸에 맞는 명령을 실행합니다.

**Git Bash**

~~~bash
export DAY08_DIR="../power_lab"
export POWER_BASE_URL="http://127.0.0.1:8011"
curl -f "$POWER_BASE_URL/ai-core/health"
curl -f "$POWER_BASE_URL/ai-core/model-info"
~~~

**PowerShell**

~~~powershell
$env:DAY08_DIR = (Resolve-Path ../power_lab).Path
$env:POWER_BASE_URL = 'http://127.0.0.1:8011'
Invoke-RestMethod "$env:POWER_BASE_URL/ai-core/health"
(Invoke-RestMethod "$env:POWER_BASE_URL/ai-core/model-info").power
~~~

`ready=true`, `window=28`, `horizon=1`, `unit=GWh`이면 아래에서 해당 난이도의 명령을 차례로 실행합니다. 두 셸에 공통으로 적용됩니다.

| 난이도 | Tool 예제 | 통합 Graph |
|---|---|---|
| Basic·Intermediate | `python 05_tool_graph.py --live-power` | `python 05_graph09.py --live-power` |
| Advanced | `python labs/05_tool_graph.py --live-power` | `python graph09/main.py --live-power` |

도구 예제에서는 같은 입력으로 API, Tool, Graph를 각각 한 번 실행해 세 결과를 비교합니다. 통합 그래프에서는 첫 호출이 성공하면 더 요청하지 않습니다. 정상 기록은 `phase=graph`, `status=ok`, `attempts=1`입니다. 예측 대상일은 2015-01-01입니다.

종료할 때 터미널 A에서 Ctrl+C를 누릅니다. 실행 위치와 오류 조치, 전날 Day08 서버를 그대로 쓰는 방법은 [실제 연동 안내](../실제연동.md)에 있습니다.

---

Day 09 · LangGraph 실습 v8
