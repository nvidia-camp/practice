"""통합 UI Fixture 서버. 실제 DB/GPU/유료 LLM과 완전히 격리(8011)."""
from types import SimpleNamespace
from app.main import create_app
from app.services.report_service import ReportService
from tools.memory_reports import MemoryReports,FixtureEmbedder
from tools.fixture_server import CASES
from app.services.errors import ServiceError
from app.rag.ids import explicit_ids

class FixtureRuntime:
    def __init__(self):
        self.settings=SimpleNamespace(max_tool_calls=4,max_model_calls=14)
        self.memory=MemoryReports()
        self.reports=ReportService(self.memory,FixtureEmbedder(),self.settings)
        self.agent=self
        self.rag_service=SimpleNamespace(ask=self.direct)
    def health(self):return {'mode':'fixture','note':'메모리 데이터 · 실제 DB/GPU/LLM 호출 없음'}
    def close(self):pass
    def direct(self,body):
        ids=explicit_ids(body.question);rid=next(iter(ids),63)
        try:row=self.memory.get(rid)
        except ServiceError:row=None
        valid=row is not None and row['embedding_fresh'] and (body.category_code is None or body.category_code==row['category_code'])
        sources=[{'source_id':f'RPT-{rid}','report_id':rid,'title':row['title'],'category_code':row['category_code'],'revision':row['revision']}] if valid else []
        return {'request_id':'fixture-direct','status':'completed' if valid else 'insufficient_evidence',
                'answer':f'가상 답변: 실제 LLM 호출 없음. [RPT-{rid}]' if valid else '가상 근거 부족',
                'sources':sources,'latency_ms':0.0}
    def ask(self,request_id,body,meter):
        # 고정 사례만 표시. 새 자연어 업무는 실제 서버에서 실행한다.
        for c in CASES.values():
            if c['question']==body.question and c.get('category_code')==body.category_code and c['http']==200 and not c.get('badjson') and not c.get('bodyfail') and isinstance(c.get('data'),dict) and 'status' in c['data']:
                return c['data']
        # 기본 질문에 대한 고정 Fixture. 정확한 DB 데이터가 아니라는 표시를 UI에 유지한다.
        if '유형별 등록 건수' in body.question:
            return CASES['count']['data']
        raise ServiceError('VALIDATION_ERROR','fixture_question')


def make_demo_app():
    app=create_app(FixtureRuntime)
    @app.middleware('http')
    async def label_fixture(request,call_next):
        response=await call_next(request)
        response.headers['X-Day33-Mode']='fixture'
        return response
    return app

if __name__=='__main__':
    import uvicorn
    print('FIXTURE ONLY: http://127.0.0.1:8011/ · 실제 DB/GPU/LLM 호출 없음')
    uvicorn.run(make_demo_app(),host='127.0.0.1',port=8011,access_log=False)
