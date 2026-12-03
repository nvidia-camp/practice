"""기존 DB와 분리된 임시 SQLite에서 API 계약 검증."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app,ROOT

DETAILS={
    'DAILY_WORK':{'work_date':'2026-12-03','progress':'검증','blockers':''},
    'EXPERIMENT':{'experiment_date':'2026-12-03','hypothesis':'가설','result_summary':'결과'},
    'RESEARCH_PLAN':{'research_goal':'목표','methodology':'방법','target_date':'2026-12-10'},
    'DATA_PROCESSING':{'dataset_name':'가상 데이터','processing_steps':'정제','quality_notes':''},
    'PROMPT':{'purpose':'검증','prompt_text':'가상 프롬프트'},
    'MEETING':{'meeting_at':'2026-12-03T10:00:00+09:00','attendees':'가상 팀원','decisions':'합의'},
}
API='/api/v1/reports'
def draft(cat='DAILY_WORK'):
    return {'category_code':cat,'title':'Day34 가상 보고서','author':'실습','content':'본문 검증','overview':'교육용으로 보고서 API 입력과 출력을 검증합니다.','details':DETAILS[cat].copy()}
class CrudTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.client=TestClient(create_app('sqlite',Path(self.tmp.name),ROOT.parent))
        self.client.__enter__()
    def tearDown(self):
        self.client.__exit__(None,None,None);self.tmp.cleanup()
    def test_six_categories(self):
        for cat in DETAILS:
            with self.subTest(cat=cat):
                d=draft(cat);r=self.client.post(API,json=d);self.assertEqual(r.status_code,201,r.text);row=r.json();rid=row['report_id'];self.assertEqual(row['revision'],1);self.assertTrue(row['editable']);self.assertEqual(row['details'],d['details']);self.assertFalse(row['embedding_fresh'])
                url=f'{API}/{rid}'
                self.assertEqual(self.client.get(url).json(),row)
                self.assertEqual(self.client.get(API,params={'keyword':'Day34 가상','category_code':cat}).json()['rows'][0]['report_id'],rid)
                d['title']='Day34 수정 보고서';d['revision']=1
                if cat=='PROMPT':d['details']['prompt_text']='변경된 프롬프트'
                r=self.client.put(url,json=d);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['revision'],2)
                if cat=='PROMPT':self.assertEqual(r.json()['active_version_no'],2)
                self.assertEqual(self.client.put(url,json=d).status_code,409)
                self.assertEqual(self.client.delete(url,params={'revision':1}).status_code,409)
                self.assertEqual(self.client.delete(url,params={'revision':2}).json(),{'report_id':rid,'deleted':True})
                self.assertEqual(self.client.get(url).status_code,404)
    def test_read_only_and_validation(self):
        self.assertFalse(self.client.get(API+'/63').json()['editable']);d=draft();d['revision']=1
        self.assertEqual(self.client.put(API+'/63',json=d).status_code,403)
        self.assertEqual(self.client.delete(API+'/63',params={'revision':1}).status_code,403)
        d=draft();d['details']={};self.assertEqual(self.client.post(API,json=d).status_code,422)
        d=draft();d['overview']='짧음';self.assertEqual(self.client.post(API,json=d).status_code,422)
        d=draft();d['details']['work_date']='2026-02-30';self.assertEqual(self.client.post(API,json=d).status_code,422)
        d=draft('MEETING');d['details']['meeting_at']='2026-12-03T10:00:00';self.assertEqual(self.client.post(API,json=d).status_code,422)
        self.assertEqual(self.client.post(API,json=draft(),headers={'Origin':'http://outside.invalid'}).status_code,403)
        self.assertEqual(self.client.get(API+'/0').status_code,422)
    def test_pagination_summary_and_immutable_category(self):
        self.assertEqual(self.client.get(API,params={'page_size':1}).json()['total'],2)
        self.assertEqual(len(self.client.get(API,params={'page_size':1}).json()['rows']),1)
        self.assertEqual(len(self.client.get(API+'/summary').json()['rows']),6)
        r=self.client.post(API,json=draft()).json();d=draft('EXPERIMENT');d['revision']=r['revision']
        self.assertEqual(self.client.put(f"{API}/{r['report_id']}",json=d).status_code,409)
        self.assertEqual(self.client.get('/health').json()['mode'],'sqlite')
        self.assertEqual(self.client.get(API+'/schema-check').json()['mode'],'sqlite')
    def test_persistence(self):
        row=self.client.post(API,json=draft()).json()
        with TestClient(create_app('sqlite',Path(self.tmp.name),ROOT.parent)) as another:
            self.assertEqual(another.get(f"{API}/{row['report_id']}").json(),row)

if __name__=='__main__':unittest.main()
