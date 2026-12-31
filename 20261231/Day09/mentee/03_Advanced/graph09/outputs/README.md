# 5교시 실행 기록 · Advanced

`03_Advanced`에서 `python graph09/main.py --case retry`를 실행하면 `graph09/outputs/mock_retry.json`이 생깁니다. 같은 모의 사례를 다시 실행하면 해당 파일을 덮어씁니다.

## 호출 횟수와 결과 비교

| 파일 | 확인할 내용 |
|---|---|
| `mock_retry.json` | `trace`에 `power`가 두 번 남고 `attempts`와 `calls.power`가 모두 2입니다. 두 번째 호출에 성공해 `status`는 `ok`입니다. |
| `mock_limit.json` | `power`를 두 번 호출했지만 두 번째도 실패했습니다. `status`는 `failed`입니다. |
| `mock_invalid.json` | `prepare`에서 27일치 입력을 거절해 `unsupported`로 갑니다. 전력 호출은 0회입니다. |
| `mock_report-fail.json` | 보고서 조회가 실패해도 `calls.report`는 1입니다. |

`trace`는 노드 방문 순서, `attempts`는 업무 호출 횟수입니다. `verify`는 방문 기록만 더합니다. 전력과 보고서의 호출 횟수를 합친 값이 `attempts`와 일치해야 합니다.

## 실제 서버에 연결한 경우

[연동 절차](../../../실제연동.md)에 따라 실행하면 전력은 `live-power_power.json`, 보고서는 `live-report_report.json`에 저장됩니다.

- `recorded_at`은 기록 시각입니다. 다음 실행 때 이전 파일은 `history/`로 이동합니다.
- `phase=input`이면 입력 파일을 준비하다 중단한 경우입니다. 그래프에 진입하지 않아 `trace`가 비어 있습니다.
- `phase=graph`이면 그래프를 실행했습니다. `status`와 `error`로 성공 여부를 확인합니다.

실행 기록에는 질문, 보고서 본문, 인증 정보를 저장하지 않습니다.

---

Day 09 · LangGraph 실습 v8
