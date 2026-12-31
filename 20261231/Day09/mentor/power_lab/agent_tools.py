"""Day08의 forecast_power 호출 형식으로 로컬 전력 서버에 요청을 보낸다."""
import httpx
from langchain_core.tools import tool


class HttpModel:
    def __init__(self, base="http://127.0.0.1:8011"):
        self.url = base.rstrip("/") + "/ai-core/predict"

    def invoke(self, req: dict) -> dict:
        # trust_env=False로 로컬 호출에서 시스템 프록시를 제외한다.
        response = httpx.post(self.url, json=req, timeout=15, trust_env=False)
        response.raise_for_status()
        return response.json()


def make_tools(provider):
    @tool
    def forecast_power(days: list[dict]) -> dict:
        """날짜별 전력 소비량 28개로 다음 날 소비량을 예측합니다."""
        # 노드는 days만 넘긴다. 서버가 요구하는 task는 여기서 붙인다.
        return provider.invoke({"task": "power", "days": days})

    return [forecast_power]
