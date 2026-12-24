from contextlib import asynccontextmanager
from datetime import date
from hashlib import sha256
import logging,os
from pathlib import Path
from typing import Literal
from fastapi import FastAPI,HTTPException,Query,Request
from fastapi.responses import FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,ConfigDict,Field,field_validator
import psycopg
from psycopg.rows import dict_row
from .agent import ReportAgent,MODEL

ROOT=Path(__file__).resolve().parent.parent
FRONT=ROOT/'frontend'
LOG=logging.getLogger('uvicorn.error')

def connect():
    return psycopg.connect(host=os.getenv('DB_HOST','127.0.0.1'),port=int(os.getenv('DB_PORT','5432')),
        dbname=os.environ['DB_NAME'],user=os.getenv('DB_USER','d05_writer'),password=os.environ['DB_PASSWORD'],
        row_factory=dict_row,connect_timeout=4,client_encoding='utf8',options='-c statement_timeout=8000')

class Clean(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
    @field_validator('*',mode='before')
    @classmethod
    def no_nul(cls,v):
        if isinstance(v,str) and '\x00' in v: raise ValueError('NUL은 입력할 수 없습니다.')
        return v
class Details(Clean):
    work_date: date
    progress: str=Field(min_length=1,max_length=300)
    blockers: str=Field(default='',max_length=1000)
class Report(Clean):
    category_code: Literal['DAILY_WORK']
    title: str=Field(min_length=1,max_length=200)
    author: str=Field(min_length=1,max_length=100)
    content: str=Field(min_length=1,max_length=20000)
    overview: str=Field(min_length=10,max_length=1000)
    details: Details

def index(db,rid,overview,vec):
    db.execute("""INSERT INTO report_embeddings(report_id,embedding,model_name,overview_hash,indexed_revision)
        VALUES (%s,%s::vector,%s,%s,1)""",(rid,str(vec),MODEL,sha256(overview.encode()).hexdigest()))
    db.execute("UPDATE reports SET index_status='ready' WHERE report_id=%s",(rid,))

@asynccontextmanager
async def lifespan(app):
    app.state.agent=ReportAgent()
    with connect() as db:
        # B의 DB가 처음 생성된 경우에만 예시의 개요를 색인한다.
        for row in db.execute("SELECT report_id,overview FROM reports WHERE index_status='pending' FOR UPDATE").fetchall():
            index(db,row['report_id'],row['overview'],app.state.agent.encode(row['overview']))
        db.execute("SELECT report_id FROM report_read_view LIMIT 1")
    LOG.info("E5 384 | DB ready | %s",os.environ['DB_NAME'])
    yield

app=FastAPI(title='Fullstack Report Agent',lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)

@app.middleware('http')
async def boundary(req:Request,call_next):
    if req.method=='POST':
        if req.headers.get('content-type','').split(';')[0].strip()!='application/json':
            return JSONResponse({'detail':'JSON만 허용합니다.'},415)
        origin=req.headers.get('origin')
        if origin and origin!=f'{req.url.scheme}://{req.headers.get("host")}':
            return JSONResponse({'detail':'같은 주소에서 작성하세요.'},403)
        if int(req.headers.get('content-length') or 0)>180000:
            return JSONResponse({'detail':'입력이 너무 깁니다.'},413)
    res=await call_next(req)
    res.headers['Cache-Control']='no-store'
    res.headers['X-Content-Type-Options']='nosniff'
    res.headers['Content-Security-Policy']="default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    return res

@app.exception_handler(psycopg.Error)
async def db_error(req,exc):
    LOG.error('Database error %s %s',type(exc).__name__,exc.sqlstate)
    return JSONResponse({'detail':'DB 연결, 초기화 상태와 앱 계정 권한을 확인하세요.'},503)

@app.get('/health')
def health():
    with connect() as db:
        db.execute("SELECT report_id FROM report_read_view LIMIT 1")
        return {'ok':True,'stage':os.getenv('STAGE','Windows'),'db':os.environ['DB_NAME'],'model':MODEL,'dim':384}

@app.post('/api/v1/reports',status_code=201)
def create(report:Report):
    vec=app.state.agent.encode(report.overview)
    d=report.details
    # 트랜잭션 한 번으로 공통 정보, 상세와 임베딩을 모두 반영한다.
    with connect() as db:
        row=db.execute("""INSERT INTO reports(category_id,overview)
          SELECT category_id,%s FROM report_categories WHERE code=%s RETURNING report_id, revision""",
          (report.overview,report.category_code)).fetchone()
        if not row: raise HTTPException(503,'DAILY_WORK 유형이 없습니다.')
        rid=row['report_id']
        db.execute("""INSERT INTO daily_work_reports(report_id,title,author,content,work_date,progress,blockers)
          VALUES (%s,%s,%s,%s,%s,%s,%s)""",(rid,report.title,report.author,report.content,d.work_date,d.progress,d.blockers))
        index(db,rid,report.overview,vec)
    LOG.info('report saved id=%s revision=%s',rid,row['revision'])
    return {**row,'title':report.title,'index_status':'ready'}

@app.get('/api/v1/reports')
def search(q:str=Query('',max_length=300),mode:Literal['title','semantic']='title',offset:int=Query(0,ge=0,le=1000000)):
    q=q.strip()
    select="""SELECT v.report_id,v.title,v.author,v.overview,v.index_status,d.work_date,"""
    tables=""" FROM report_read_view v JOIN daily_work_reports d USING (report_id) """
    if mode=='semantic' and q:
        vec=app.state.agent.encode(q,query=True)
        stmt=select+"1 - (e.embedding <=> %s::vector) AS score"+tables+"""
          JOIN report_embeddings e USING (report_id) WHERE e.model_name=%s ORDER BY score DESC,v.report_id DESC"""
        args=(str(vec),MODEL)
    else:
        stmt=select+"NULL AS score"+tables+"WHERE strpos(lower(v.title),lower(%s))>0 ORDER BY v.report_id DESC"
        args=(q,)
    with connect() as db:
        rows=db.execute(stmt+" LIMIT 13 OFFSET %s",(*args,offset)).fetchall()
        total=db.execute("SELECT count(*) AS n FROM report_read_view").fetchone()['n']
    return {'items':rows[:12],'more':len(rows)>12,'total':total}

@app.get('/api/v1/reports/{report_id}')
def get_report(report_id:int):
    if not 0<report_id<=9223372036854775807: raise HTTPException(404,'보고서를 찾지 못했습니다.')
    with connect() as db:
        row=db.execute("""SELECT v.*,d.work_date,d.progress,d.blockers FROM report_read_view v
         JOIN daily_work_reports d USING(report_id) WHERE v.report_id=%s""",(report_id,)).fetchone()
    if not row: raise HTTPException(404,'보고서를 찾지 못했습니다.')
    row['details']={k:row.pop(k) for k in ('work_date','progress','blockers')}
    return row

@app.get('/api/v1/reports/{report_id}/summary')
def summary(report_id:int):
    return app.state.agent.summarize(get_report(report_id))

@app.get('/')
def home():return FileResponse(FRONT/'index.html')
app.mount('/static',StaticFiles(directory=FRONT),name='static')
