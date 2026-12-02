"""B-01/B-12: python -m app.main 또는 uvicorn app.main:app."""
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Lock
import logging
from fastapi import FastAPI,Request
from fastapi.exceptions import RequestValidationError, ResponseValidationError
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from app.api.rag import router as rag_router
from app.api.agent import router as agent_router
from app.api.reports import router as reports_router
from app.services.errors import ServiceError, log_request_error

# [시작] Application 구성: Router 등록, 예외 처리, Runtime lazy 생성, 정적 파일 제공을 묶는다.
def create_app(runtime_factory=None):
    # Lazy DI: import/Swagger/422 검증에 DB·GPU·키가 없어도 된다.
    if runtime_factory is None:
        def runtime_factory():
            from app.core.runtime import Runtime
            return Runtime()
    holder={};lock=Lock()
    def get_runtime():
        with lock:
            if 'runtime' not in holder:
                holder['runtime']=runtime_factory()
            return holder['runtime']
    @asynccontextmanager
    async def lifespan(app):
        try:
            yield  # Application 동작 구간
        finally:
            if 'runtime' in holder:
                holder.pop('runtime').close()
    app=FastAPI(title='Day33 Report AI Management Service',version='1.3',lifespan=lifespan)
    app.state.get_runtime=get_runtime
    @app.exception_handler(ServiceError)
    async def known(request,exc):
        log_request_error(request, exc, exc.http_status)
        return JSONResponse(status_code=exc.http_status,content=exc.envelope())
    @app.exception_handler(RequestValidationError)
    async def invalid(request,exc):
        log_request_error(request, exc, 422)
        return JSONResponse(status_code=422,content=ServiceError('VALIDATION_ERROR').envelope())
    @app.exception_handler(NotImplementedError)
    async def todo(request,exc):
        log_request_error(request, exc, 500)
        return JSONResponse(status_code=500,content=ServiceError('NOT_IMPLEMENTED').envelope())
    @app.exception_handler(ResponseValidationError)
    async def invalid_response(request,exc):
        log_request_error(request, exc, 500)
        return JSONResponse(status_code=500,content=ServiceError('OUTPUT_CONTRACT_ERROR','response_schema').envelope())
    @app.middleware('http')
    async def safe_unexpected_error(request,call_next):
        # 일반 Exception 처리기만으로는 ASGI 서버가 원본 traceback을 기록할 수 있다.
        # 현재의 비스트리밍 HTTP API에서는 여기에서 예외를 종료하고 안전한 종류만 기록한다.
        try:
            return await call_next(request)
        except Exception as exc:
            log_request_error(request, exc, 500)
            return JSONResponse(status_code=500,content=ServiceError('INTERNAL_ERROR','internal_error').envelope())
    @app.get('/health')
    def health():
        return get_runtime().health()
    # APIRouter의 prefix와 route를 결합해 /api/v1/rag/ask를 등록한다.
    app.include_router(rag_router)
    app.include_router(agent_router)
    app.include_router(reports_router)
    # [Browser 최초 접속] GET /는 index.html을 보내고 Browser가 CSS/JS를 추가 요청한다.
    # 정적 파일 요청만으로 GPU·DB·LLM을 호출하지 않는다. POST /api/v1/agent/ask에서 업무가 실행된다.
    # Day33: 같은 서버에서 HTML·CSS·JS 제공. 프로젝트 루트나 .env를 mount하지 않는다.
    static_dir = Path(__file__).resolve().parent / 'static'
    app.mount('/static', StaticFiles(directory=static_dir), name='static')

    @app.get('/', include_in_schema=False)
    def index():
        return FileResponse(static_dir / 'index.html')

    return app
app=create_app()
if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=8000,access_log=False)
