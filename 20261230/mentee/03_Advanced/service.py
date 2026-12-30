# 7교시 · 기존 보고서 앱에 AI Core API 연결  |  수강생 · Advanced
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
# python requests_demo.py "$BASE"
# python agent_tools.py --http --base "$BASE"
# python agent_demo.py --via all --with-http --base "$BASE"
# python test_work.py 7
# 이 파일은 existing_app이 불러옵니다. 보고서 63번까지 검사하려면 창 A의 통합 앱을 사용하세요.
# 8010이 사용 중이면 A의 --port와 B의 BASE를 함께 변경하세요. 7교시를 마치면 창 A에서 Ctrl+C를 누르세요.

"""단독 실행은 python -m uvicorn service:app --port 8010 입니다."""
from contextlib import asynccontextmanager
import logging
from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from ai_core import Core, Request


class Runtime:
    core = None


runtime = Runtime()


@asynccontextmanager
async def lifespan(app):
    # 시작할 때 한 번 로드하고, 파일이 잘못됐을 때도 준비 실패를 조회하게 합니다.
    try:
        runtime.core = Core()
    except Exception:
        runtime.core = None
        logging.exception("설정, 파일, 모델 구조를 점검하세요.")
    try:
        yield
    finally:
        runtime.core = None


router = APIRouter(prefix="/ai-core", lifespan=lifespan)


def ready():
    if runtime.core is None:
        raise HTTPException(503, "모델이 준비되지 않았습니다.")
    return runtime.core


@router.get("/health")
def health():
    ready()
    return {"ready": True}


@router.get("/model-info")
def info():
    return ready().info()


@router.post("/predict")
def predict(req: Request):
    try:
        return ready().invoke(req)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


app = FastAPI(title="Day 08 · AI Core")
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def bad_input(request, exc):
    # 검증 오류에 사진 원문을 포함하지 않습니다.
    return JSONResponse(status_code=422, content={"errors":[
        {"field":list(e["loc"]), "message":e["msg"]} for e in exc.errors()]})
