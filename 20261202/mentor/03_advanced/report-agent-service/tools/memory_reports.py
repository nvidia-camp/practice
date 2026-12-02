"""Fixture 전용 저장소. 실제 DB/임베딩 실행 증거가 아니다."""
from copy import deepcopy
from threading import RLock
from app.schemas.reports import DETAILS
from app.services import report_steps as steps
from app.services.report_service import WriteScope
from app.services.errors import ServiceError
from app.db.repository import CATEGORIES


def sample_draft(category='DAILY_WORK',title='Day33 통합 검증 보고서'):
    detail={
        'EXPERIMENT':{'experiment_date':'2026-12-02','hypothesis':'동일 평가 조건을 사용한다.','result_summary':'근거 표시를 검증했다.'},
        'DAILY_WORK':{'work_date':'2026-12-02','progress':'API 연결 및 RAG 검증','blockers':''},
        'RESEARCH_PLAN':{'research_goal':'검색 근거 정확도 향상','methodology':'기준선과 비교군 평가','target_date':'2026-12-31'},
        'DATA_PROCESSING':{'dataset_name':'교육용 가상 데이터','processing_steps':'정제 및 검증','quality_notes':''},
        'PROMPT':{'purpose':'출처 인용 검증','prompt_text':'문서 근거를 확인해 답한다.'},
        'MEETING':{'meeting_at':'2026-12-02T09:30:00+09:00','attendees':'실습 참여자','decisions':'API 통합 검증을 진행한다.'},
    }[category]
    return {'category_code':category,'title':title,'author':'Day33 실습',
            'content':'교육용 보고서: 검색 근거를 확인하고 실제 API와 임베딩의 결과를 검증한다.',
            'overview':'교육용 보고서의 검색 근거 인용 및 API 통합 검증을 수행한다.', 'details':detail}


class MemoryReports:
    def __init__(self):
        self.scope=WriteScope('[D33-0123456789ab] ')
        self.lock=RLock();self.rows={};self.vectors={};self.prompt_history={};self.sequence=1000
        # 기존 자료는 수정/삭제 불가로 시연한다. 실제 데이터는 아니다.
        d=sample_draft('RESEARCH_PLAN','RAG 검색 품질 개선 (Fixture)')
        self.rows[63]={**d,'report_id':63,'revision':1,'index_status':'ready','active_version_no':None}
        self.vectors[63]=(1,d['overview'])

    def check_schema(self):
        from app.db.report_repository import EXPECTED
        return {'status':'ready','database':'report_agent_lab','checked_tables':sorted(EXPECTED),'vector_dimension':384}

    def get(self,rid):
        with self.lock:
            if rid not in self.rows:raise ServiceError('REPORT_NOT_FOUND','report_missing')
            row=deepcopy(self.rows[rid]);row['editable']=self.scope.owns(row['title'])
            row['embedding_fresh']=row['index_status']=='ready' and self.vectors.get(rid)==(row['revision'],row['overview'])
            return row

    def list(self,category,keyword,page,page_size):
        with self.lock:
            rows=[self.get(rid) for rid in sorted(self.rows,reverse=True)]
            rows=[r for r in rows if (category is None or r['category_code']==category) and (not keyword or keyword.lower() in r['title'].lower())]
            offset=steps.page_offset(page,page_size)
            fields=('report_id','title','category_code','revision','index_status','embedding_fresh','editable')
            return {'rows':[{k:r[k] for k in fields} for r in rows[offset:offset+page_size]],'total':len(rows),'page':page,'page_size':page_size}

    def summary(self):
        with self.lock:
            rows=[self.get(rid) for rid in self.rows]
            return {'rows':[{'category_code':c,'report_count':sum(r['category_code']==c for r in rows),'fresh_count':sum(r['category_code']==c and r['embedding_fresh'] for r in rows)} for c in sorted(CATEGORIES)]}

    def create(self,draft):
        with self.lock:
            fields=steps.common_values(draft);fields['title']=self.scope.tag(fields['title'])
            self.sequence+=1;rid=self.sequence
            self.rows[rid]={**fields,'category_code':draft.category_code,'details':deepcopy(draft.details),
                            'report_id':rid,'revision':1,'index_status':'pending','active_version_no':1 if draft.category_code=='PROMPT' else None}
            if draft.category_code=='PROMPT':self.prompt_history[rid]=[draft.details['prompt_text']]
            return self.get(rid)

    def index_target(self,rid,revision):
        row=self.get(rid)
        if not row['editable']:raise ServiceError('WRITE_SCOPE_DENIED','report_write_scope')
        if revision!=row['revision']:raise ServiceError('REPORT_CONFLICT','revision_conflict')
        return row

    def update(self,rid,draft):
        with self.lock:
            old=self.index_target(rid,draft.revision)
            if old['category_code']!=draft.category_code:raise ServiceError('REPORT_CONFLICT','category_immutable')
            values=steps.common_values(draft);values['title']=self.scope.tag(values['title'])
            version=old['active_version_no']
            if draft.category_code=='PROMPT':
                changed=old['details']['prompt_text']!=draft.details['prompt_text']
                version=steps.next_prompt_version(version,changed)
                if changed:self.prompt_history[rid].append(draft.details['prompt_text'])
            self.rows[rid].update(**values,details=deepcopy(draft.details),revision=steps.next_revision(old['revision']),index_status='pending',active_version_no=version)
            return self.get(rid)

    def delete(self,rid,revision):
        with self.lock:
            self.index_target(rid,revision);del self.rows[rid]
            self.vectors.pop(rid,None);self.prompt_history.pop(rid,None)
            return {'report_id':rid,'deleted':True}

    def store_vector(self,before,vector):
        with self.lock:
            current=self.index_target(before['report_id'],before['revision'])
            if not steps.same_document(before,current):raise ServiceError('REPORT_CONFLICT','revision_conflict')
            # 같은 변환 코드를 검사하되 실제 vector 저장은 하지 않는다.
            steps.vector_literal(vector);steps.overview_digest(before['overview'])
            rid=before['report_id'];self.vectors[rid]=(before['revision'],before['overview'])
            self.rows[rid]['index_status']='ready'
            return self.get(rid)

    def mark_failed(self,before):
        with self.lock:
            current=self.index_target(before['report_id'],before['revision'])
            if steps.same_document(before,current) and not current['embedding_fresh']:
                self.rows[before['report_id']]['index_status']='failed'


class FixtureEmbedder:
    def encode_passage(self,overview,meter):
        steps.passage_text(overview)
        return [1.0]+[0.0]*383
