"""보고서 조회용 모의 응답과 기존 보고서 Agent의 HTTP 클라이언트."""
import ssl
import httpx
from app.core.settings import Settings
from app.services.errors import CallFailure


def fake_report(query: str) -> dict:
    return {"status": "completed", "answer": "[모의] 보고서 조회를 마쳤습니다.",
            "sources": [], "tool_trace": []}


def report_http(question: str, *, settings: Settings) -> dict:
    # 외부 요청은 호출 허용 설정과 서버 주소가 모두 있어야 한다.
    if not settings.allow_report_live:
        raise CallFailure("report_live_disabled")
    if not settings.report_base_url:
        raise CallFailure("report_not_configured")
    headers = {"X-Lab-Token": settings.report_lab_token} if settings.report_lab_token else {}
    try:
        ctx = ssl.create_default_context(cafile=settings.report_ca_file or None)
        with httpx.Client(timeout=60, verify=ctx, trust_env=False) as client:
            r = client.post(settings.report_base_url + "/api/v1/agent/ask",
                            json={"question": question, "category_code": None}, headers=headers)
            r.raise_for_status()
            return r.json()
    except (httpx.HTTPError, httpx.InvalidURL, ValueError, OSError, RecursionError):
        raise CallFailure("report_request_failed") from None
