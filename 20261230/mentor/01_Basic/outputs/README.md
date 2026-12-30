# 실습 기록

`predictions.json`은 6교시의 추론 결과입니다. `model_info.json`에는 사용한 모델의 구조를 기록합니다. `python inspect_models.py`로 기준 입력을 다시 실행하면 `model_structure.json`에서 층별 입출력과 파라미터 수를 확인할 수 있습니다. 7교시에는 `http.json`과 `agent_all.json`, 8교시에는 `verification.json`과 `handoff.json`을 확인합니다.

재실행하면 같은 이름의 JSON이 갱신됩니다. 교환별 기록은 `handoff_history`에도 누적됩니다. 다른 모델과 대조할 기록은 별도 폴더에 보관하세요. `python report.py --run run4`는 현재 실행 기록으로 새 Markdown 초안을 생성합니다. 전력 모델의 실행 폴더명과 보고서의 사용 경로를 일치시키세요.
