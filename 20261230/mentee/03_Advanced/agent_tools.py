# 7교시 · LangChain 도구에서 예측 호출  |  수강생 · Advanced
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# 먼저 7교시까지의 과제를 저장하세요. 7교시 수정 파일은 model_slot.py · mcp_stdio.py · mcp_client.py입니다.
# 창 A · 서버를 이미 켰다면 창 B로 이동하세요. 코드를 고쳤다면 Ctrl+C로 종료한 후 다시 시작하세요.
# cd "/c/workspace/Day08/mentee/03_Advanced"
# python -m uvicorn existing_app:app --host 127.0.0.1 --port 8010
# 창 B · 창 A에 Application startup complete가 보이면 A는 켜 두고 새 Git Bash에서 실행하세요.
# cd "/c/workspace/Day08/mentee/03_Advanced"
# BASE=http://127.0.0.1:8010
# curl -fsS "$BASE/reports/63"
# curl -fsS "$BASE/ai-core/health"
# curl -fsS "$BASE/ai-core/model-info"
# health가 {"ready":true}이고 모델 정보가 보이면 같은 창 B에서 이어서 실행합니다.
# python agent_tools.py --http --base "$BASE"
# 선택 · 서버 없이 로컬 도구만 확인하려면 같은 폴더에서 이 명령만 실행합니다.
# python agent_tools.py
# 8010이 사용 중이면 A의 --port와 B의 BASE를 함께 변경하세요. 7교시를 마치면 창 A에서 Ctrl+C를 누르세요.

"""같은 업무를 맡는 로컬 호출과 HTTP 호출을 교체하고 LangChain Tool로 연결합니다."""
import json
import httpx
from ai_core import Core, Table, Picture, Power, samples


class HttpModel:
    def __init__(self, base="http://127.0.0.1:8010"):
        self.url = base.rstrip("/") + "/ai-core/predict"

    def invoke(self, req):
        r = httpx.post(self.url, json=req.model_dump(mode="json"), timeout=15, trust_env=False)
        r.raise_for_status()
        return r.json()


def make_tools(provider):
    from langchain_core.tools import tool

    @tool
    def classify_table(values: dict[str,float]) -> dict:
        """저장된 열 이름과 원 측정값으로 표 한 행을 분류합니다."""
        return provider.invoke(Table(task="table", values=values))

    @tool
    def classify_photo(image_b64: str) -> dict:
        """JPEG 또는 PNG 사진 한 장의 Base64로 동물 종류를 분류합니다."""
        return provider.invoke(Picture(task="image", image_b64=image_b64))

    @tool
    def forecast_power(days: list[dict]) -> dict:
        """연속 28일의 date와 gwh 목록으로 다음 날 전력 소비량을 예측합니다."""
        return provider.invoke(Power(task="power", days=days))

    return [classify_table, classify_photo, forecast_power]


def run(provider):
    # Tool 선택 결과를 고정해 유료 LLM 없이 전송 경로만 재현합니다.
    tools = make_tools(provider)
    results = []
    for t, req in zip(tools, samples()):
        args = req.model_dump(mode="json", exclude={"task"})
        result = t.invoke(args)
        print(t.name, result)
        results.append(result)
    return results


if __name__ == "__main__":
    import sys
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--http",action="store_true")
    p.add_argument("--base",default="http://127.0.0.1:8010")
    opts=p.parse_args()
    run(HttpModel(opts.base) if opts.http else Core())
