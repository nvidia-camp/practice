"""Day34 CRUD 공통 실습 실행 진입점. 하나의 교체 가능한 static 폴더를 동일 Origin에서 제공한다.
python -m app.main              : 안전한 독립 SQLite 실습
python -m app.main --postgres   : 기존 Day33 PostgreSQL (명시적 선택)
"""
import argparse
import logging
import os
from pathlib import Path
from types import SimpleNamespace
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError, ResponseValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from app.api.reports import router
from app.services.errors import ServiceError
from app.services.report_service import ReportService,WriteScope
from app.db.sqlite_repository import SQLiteRepository
ROOT=Path(__file__).resolve().parents[1]

def create_app(mode='sqlite',data_dir=None,front_root=None):
    data_dir=Path(data_dir or ROOT/'outputs');front_root=Path(front_root or ROOT.parent)
    if mode not in ('sqlite','postgres'):raise ValueError('unknown mode')
    scope=WriteScope.load(data_dir/f'write_scope_{mode}.txt')
    db=None
    if mode=='postgres':
        from dotenv import load_dotenv
        from sqlalchemy.engine import make_url
        from app.db.connection import Database
        from app.db.postgres_repository import ReportRepository
        load_dotenv(ROOT/'.env',override=False)
        url=os.getenv('DATABASE_URL','')
        try:
            parsed=make_url(url)
            if parsed.drivername!='postgresql+psycopg' or parsed.database!='report_agent_lab':raise ValueError()
        except Exception:
            raise ServiceError('CONFIG_INVALID','database_url') from None
        db=Database(SimpleNamespace(database_url=url,db_timeout_ms=10000));repo=ReportRepository(db,scope)
    else:
        repo=SQLiteRepository(data_dir/'reports.sqlite3',scope)
    reports=ReportService(repo)
    @asynccontextmanager
    async def lifespan(app):
        try:
            yield
        finally:
            if db:db.close()
    app=FastAPI(title='Day34 Report CRUD Frontend Lab',version='1.0',lifespan=lifespan)
    app.state.get_runtime=lambda:SimpleNamespace(reports=reports)
    @app.exception_handler(ServiceError)
    async def known(request,exc):
        logging.getLogger('uvicorn.error').warning('CRUD error=%s reason=%s diagnostic=%s',exc.code,exc.reason,exc.diagnostic)
        return JSONResponse(status_code=exc.http_status,content=exc.envelope())
    @app.exception_handler(RequestValidationError)
    async def invalid(request,exc):
        return JSONResponse(status_code=422,content=ServiceError('VALIDATION_ERROR','request_schema').envelope())
    @app.exception_handler(ResponseValidationError)
    async def invalid_response(request,exc):
        return JSONResponse(status_code=500,content=ServiceError('INTERNAL_ERROR','response_schema').envelope())
    @app.middleware('http')
    async def safe_error(request,call_next):
        try:return await call_next(request)
        except Exception as exc:
            logging.getLogger('uvicorn.error').error('unexpected type=%s',type(exc).__name__)
            return JSONResponse(status_code=500,content=ServiceError('INTERNAL_ERROR','internal_error').envelope())
    # schema-check는 원본과 달리 실습 저장소 구분을 명시한다. Frontend 구현 대상은 아니다.
    @app.get('/api/v1/reports/schema-check',tags=['실습 환경'])
    def schema_check():return {'mode':mode,**reports.check_schema()}
    @app.get('/health',tags=['실습 환경'])
    def health():return {'mode':mode,'status':'running','scope':'CRUD only','llm':False,'indexing':False}
    app.include_router(router)
    @app.get('/',include_in_schema=False)
    def home():return RedirectResponse('/static/')
    # mentor/static 또는 mentee/static을 통째로 교체해도 API와 저장소는 그대로 사용한다.
    app.mount('/static',StaticFiles(directory=front_root/'static',html=True),name='static')
    return app

if __name__=='__main__':
    import uvicorn
    p=argparse.ArgumentParser();p.add_argument('--postgres',action='store_true');p.add_argument('--port',type=int,default=8000);args=p.parse_args()
    mode='postgres' if args.postgres else 'sqlite'
    try:app=create_app(mode)
    except ServiceError as exc:raise SystemExit(f'환경 설정 오류: {exc.message} ({exc.code})') from None
    print(f'Day34 CRUD LAB | mode={mode} | http://127.0.0.1:{args.port}/docs')
    uvicorn.run(app,host='127.0.0.1',port=args.port)
