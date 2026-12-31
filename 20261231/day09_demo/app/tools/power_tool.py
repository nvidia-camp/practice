"""다음 날 전력 예측. 모의 함수는 고정값, HTTP 함수는 전력 서버의 결과를 반환한다."""
from datetime import date, timedelta
import httpx
from app.core.settings import Settings
from app.services.errors import CallFailure


def sample_days() -> list[dict]:
    # 테스트 전용 생성 입력. 실제 전력 측정 자료가 아님.
    return [{"date": (date(2020, 1, 1) + timedelta(days=i)).isoformat(), "gwh": 1000.0}
            for i in range(28)]


def fake_power(days: list[dict]) -> dict:
    return {"task": "power", "model": "fixture", "value": 1234.0, "unit": "GWh",
            "date": (date.fromisoformat(days[-1]["date"]) + timedelta(days=1)).isoformat()}


def power_http(days: list[dict], *, settings: Settings) -> dict:
    # 여기서는 한 번만 요청한다. 재시도 여부는 after_verify가 정한다.
    try:
        with httpx.Client(timeout=15, trust_env=False) as client:
            r = client.post(settings.power_base_url + "/ai-core/predict",
                            json={"task": "power", "days": days})
            if r.status_code == 503:
                raise CallFailure("model_unavailable", retryable=True)
            r.raise_for_status()
            return r.json()
    except (httpx.ConnectError, httpx.TimeoutException):
        raise CallFailure("power_connection", retryable=True) from None
    except (httpx.HTTPError, httpx.InvalidURL, ValueError, OSError, RecursionError):
        raise CallFailure("power_http_or_json") from None
