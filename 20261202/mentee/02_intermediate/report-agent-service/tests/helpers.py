from types import SimpleNamespace
from app.schemas.agent import ModelAnswer, AskResponse
from app.db.repository import CATEGORIES

class Repo:
    def __init__(self): self.calls=[]
    def search_by_title(self,keyword,category,limit):
        self.calls.append(('title',keyword,category,limit))
        return {'status':'found','keyword':keyword,'rows':[{'report_id':63,'title':keyword+' 연구','category_code':category or 'RESEARCH_PLAN'}]}
    def get_report_detail(self,rid,category):
        self.calls.append(('detail',rid,category))
        return {'status':'found','report_id':rid,'row':{'report_id':rid,'title':'RAG 연구','category_code':category or 'RESEARCH_PLAN','revision':1,'content_preview':'테스트용 본문','truncated':False}}
    def count_reports_by_category(self,category):
        self.calls.append(('count',category))
        return {'status':'found','rows':[{'category_code':c,'report_count':0 if c!='RESEARCH_PLAN' else 3} for c in sorted({category} if category else CATEGORIES)]}
    def lookup(self,rid,category=None):
        self.calls.append(('status',rid,category))
        return {'status':'found','report_id':rid,'category_code':category or 'RESEARCH_PLAN','index_status':'ready','revision':1,'embedding_fresh':True}

def entry(name,args,result,cid='c1',round_no=1,category=None):
    return {'call_id':cid,'round':round_no,'name':name,'result':result,'args':{'requested':args,'category':category}}

def trace(entries):return [{'tool_call_id':e['call_id'],'tool':e['name'],'status':e['result']['status']} for e in entries]

def title_detail():
    from app.services.task import task_spec
    repo=Repo();spec=task_spec('제목에 RAG가 들어간 보고서를 찾아서 첫 번째 보고서의 상세 내용을 알려줘.')
    entries=[entry('search_by_title',{'keyword':'RAG','category_code':None,'limit':5},repo.search_by_title('RAG',None,5)),entry('get_report_detail',{'report_id':63},repo.get_report_detail(63,None),'c2',2)]
    return spec,entries

def answer():return ModelAnswer(status='completed',answer='완료',source_ids=[])

def settings():return SimpleNamespace(max_model_calls=4,max_tool_calls=2,retrieve_k=8,context_k=3)
