"""도구 연결과 통합 실행기의 공용 HTTP 연결. 전송 실패와 업무 결과의 유효성은 별개로 판단합니다."""
from datetime import date, timedelta
import json
import math
import os
from pathlib import Path
import ssl

import httpx


class CallFailure(Exception):
    """Node가 실패 사유와 재시도 가능 여부를 읽을 수 있게 하는 공통 예외."""

    def __init__(self, code: str, retryable: bool = False):
        super().__init__(code)
        self.code = code
        self.retryable = retryable


# 파일을 열지 못했을 때와 Graph가 요청을 거절했을 때를 구분합니다.
# 원본 데이터·경로·인증 정보를 출력하지 않고 오류 코드로 조치할 내용을 안내합니다.
INPUT_HINTS = {
    "power_file": "graph09/data/power_request.json의 위치와 읽기 권한을 확인하세요.",
    "power_json": "graph09/data/power_request.json을 UTF-8 JSON으로 복원하세요.",
    "power_input": "task가 power인지, days가 날짜순으로 연속된 28일의 date·gwh 목록인지 확인하세요.",
}


def load_days() -> list[dict]:
    """도구 연결과 통합 그래프의 실제 예측에서 쓸 Day08 요청을 Graph 실행 전에 확인합니다."""
    path = Path(__file__).resolve().parents[1] / "data" / "power_request.json"
    try:
        # utf-8-sig는 Windows에서 저장한 BOM 포함 UTF-8도 읽을 수 있습니다.
        request = json.loads(path.read_text(encoding="utf-8-sig"))
    except OSError:
        raise CallFailure("power_file") from None
    except (ValueError, RecursionError):
        raise CallFailure("power_json") from None
    # JSON 배열이나 null도 올바른 JSON이므로 객체인지 확인한 뒤 키에 접근합니다.
    if (not isinstance(request, dict) or set(request) != {"task", "days"}
            or request["task"] != "power" or not valid_days(request["days"])):
        raise CallFailure("power_input")
    return request["days"]


def valid_days(days) -> bool:
    """Day08의 Power 스키마에 맞춰 실제 API로 보낼 입력을 먼저 점검합니다."""
    if not isinstance(days, list) or len(days) != 28:
        return False
    previous = None
    for point in days:
        if not isinstance(point, dict) or set(point) != {"date", "gwh"}:
            return False
        gwh = point["gwh"]
        # bool은 int의 하위 자료형이므로 자료형을 정확히 비교합니다.
        if type(gwh) not in (float, int) or not 0 < gwh <= 100_000 or not math.isfinite(gwh):
            return False
        try:
            day = date.fromisoformat(point["date"])
        except (ValueError, TypeError):
            return False
        if day.isoformat() != point["date"]:
            return False
        if previous is not None and day - previous != timedelta(days=1):
            return False
        previous = day
    return previous != date.max


def power_base() -> str:
    return os.getenv("POWER_BASE_URL", "http://127.0.0.1:8010").rstrip("/")


def power_request(endpoint: str, body: dict | None = None) -> dict:
    """상태 확인은 GET, 입력 사전을 전달하는 예측은 POST로 동작합니다."""
    try:
        # trust_env=False는 교육용 로컬 요청이 시스템 프록시로 나가는 일을 방지합니다.
        url = f"{power_base()}/ai-core/{endpoint}"
        with httpx.Client(timeout=15, trust_env=False) as client:
            response = client.get(url) if body is None else client.post(url, json=body)
            if response.status_code == 503:
                raise CallFailure("model_unavailable", retryable=True)
            response.raise_for_status()
            return response.json()
    except (httpx.ConnectError, httpx.TimeoutException):
        raise CallFailure("power_connection", retryable=True) from None
    except (httpx.HTTPError, httpx.InvalidURL, ValueError, OSError):
        # 422 등 입력 오류는 같은 요청을 다시 보내도 해결되지 않습니다.
        raise CallFailure("power_http_or_json") from None


def power_http(days: list[dict]) -> dict:
    """5교시 HTTP 경로. 이 함수 자체에는 반복문이 없고 Graph가 재시도를 결정합니다."""
    if not valid_days(days):
        raise CallFailure("power_input")
    return power_request("predict", {"task": "power", "days": days})


def report_http(question: str) -> dict:
    """기존 보고서 Agent에 한 번만 위임합니다. 실제 LLM 요금이 발생할 수 있습니다."""
    if os.getenv("ALLOW_REPORT_LIVE") != "1":
        raise CallFailure("report_live_disabled")
    base = os.getenv("REPORT_BASE_URL", "").rstrip("/")
    if not base:
        raise CallFailure("report_not_configured")
    if not isinstance(question, str) or not 5 <= len(question.strip()) <= 1000:
        raise CallFailure("report_input")
    token = os.getenv("REPORT_LAB_TOKEN")
    headers = {"X-Lab-Token": token} if token else {}
    ca = os.getenv("REPORT_CA_FILE")
    try:
        # 인증서 검증을 유지하고 로컬 실습 서버의 CA가 있을 때만 직접 지정합니다.
        tls = ssl.create_default_context(cafile=ca) if ca else True
        with httpx.Client(timeout=60, verify=tls, trust_env=False) as client:
            response = client.post(
                base + "/api/v1/agent/ask",
                json={"question": question.strip(), "category_code": None},
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    except (httpx.HTTPError, httpx.InvalidURL, ValueError, OSError):
        # 요청 본문과 인증 정보는 출력하지 않습니다. 보고서 호출은 자동 재시도하지 않습니다.
        raise CallFailure("report_request_failed") from None
