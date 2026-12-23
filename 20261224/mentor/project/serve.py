"""교육용 배포 경계: TLS는 Uvicorn, 네트워크 제한은 Host/SG가 담당한다."""
import os, secrets, json
from pathlib import Path
from threading import Lock
from fastapi import Request
from fastapi.responses import JSONResponse
from app.main import create_app

def install_lab_guard(app, token, allow_paid=False, max_requests=4, service_id="day05"):
    if len(token) < 32 or not 1 <= max_requests <= 20:
        raise ValueError("invalid lab token/budget")
    lock = Lock()
    state = {"used": 0, "busy": False}

    @app.get("/healthz")
    def alive():
        # Process liveness only. No DB access and no paid LLM call.
        return {"status": "alive", "service_id": service_id, "app_id":os.environ.get("APP_ID",""), "paid":allow_paid}

    @app.middleware("http")
    async def guard(request: Request, call_next):
        path = request.url.path
        if path == "/healthz" and request.method == "GET":
            return await call_next(request)
        supplied = request.headers.get("X-Lab-Token", "")
        if not secrets.compare_digest(supplied.encode("utf-8"), token.encode("utf-8")):
            return JSONResponse({"error": "LAB_TOKEN_REQUIRED"}, status_code=401)
        if path == "/health" and request.method == "GET":
            return await call_next(request)
        if path != "/api/v1/agent/ask" or request.method != "POST":
            return JSONResponse({"error":"LAB_ROUTE_DISABLED"},status_code=404)
        with lock:
            if not allow_paid:
                return JSONResponse({"error": "PAID_CALL_NOT_ALLOWED"}, status_code=403)
            if state["busy"] or state["used"] >= max_requests:
                return JSONResponse({"error": "LAB_REQUEST_LIMIT"}, status_code=429)
            state["busy"] = True
            state["used"] += 1  # 실패한 요청도 차감: 비용 0원 보장이 아님.
        try:
            return await call_next(request)
        finally:
            with lock:
                state["busy"] = False
    return app

def make_app():
    deployed = json.loads(Path('/app/origin.json').read_text(encoding='utf8'))['app_id']
    if deployed != os.environ.get('APP_ID'):
        raise RuntimeError('Image identity mismatch. Rebuild your own image.')
    return install_lab_guard(create_app(), os.environ.get("LAB_TOKEN", ""),
        os.environ.get("LAB_ALLOW_PAID", "false").lower() == "true",
        int(os.environ.get("LAB_MAX_PAID_REQUESTS", "1")),
        os.environ.get("SERVICE_ID", "day05"))
