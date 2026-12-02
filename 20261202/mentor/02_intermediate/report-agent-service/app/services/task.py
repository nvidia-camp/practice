"""교실 Task의 완료 기준. 범용 자연어 이해나 사용자 인증 모듈이 아니다."""
from dataclasses import dataclass, field
import re
from app.rag.ids import explicit_ids
from app.services.errors import ServiceError

@dataclass(frozen=True)
class TaskSpec:
    required: frozenset[str]
    ids: frozenset[int] = field(default_factory=frozenset)
    keyword: str | None = None
    first_detail: bool = False


# 지원하는 제목 표현: 큰따옴표 안 문자열 또는 ASCII Keyword.
TITLE_PATTERN = re.compile(r'제목에\s*(?:"([^"\n]+)"|([A-Za-z0-9_%.-]+))\s*(?:이|가)?\s*(?:들어간|포함된)')


def task_report_ids(question):
    # 제목 검색어 자체의 RPT-번호는 검색할 문자열이지 조회 대상 ID가 아니다.
    return explicit_ids(TITLE_PATTERN.sub(' ', question))


def task_spec(question):
    # 교육용 지원 패턴이다. 모든 자연어 업무·권한을 판별하는 코드는 아니다.
    q = question.strip()
    title = TITLE_PATTERN.search(q)
    ids = frozenset(task_report_ids(q))
    # 제목 문자열에 포함된 '상세', '내용' 등을 별도 업무 요청으로 해석하지 않는다.
    q = TITLE_PATTERN.sub(' ', q)
    # 명시적인 전문 조회/변경 요청은 이번 preview·Read-only 계약 밖이다.
    # 이 검사는 대표 표현의 보완일 뿐 보안 정책이나 완전한 의도 분석이 아니다.
    if re.search(r'원문\s*전체|전체\s*원문|본문\s*전체|전체\s*본문|전문\s*(?:을|를)|(?:삭제|수정|등록|변경|승인|전송|발송)\s*(?:해\s*(?:줘|주세요|라)|하(?:라|세요|고))', q):
        return None
    detail = bool(re.search(r'상세|원문', q))
    status = bool(re.search(r'인덱싱|인덱스\s*상태|index_status|revision|리비전|embedding_fresh', q, re.I))
    count = bool(re.search(r'유형별|종류별|카테고리별', q) and re.search(r'건수|몇\s*건|개수', q))
    rag = bool(re.search(r'핵심|요약|내용|근거|관련\s*연구|의미\s*검색', q))
    if title and not (ids or count or status):
        keyword = (title.group(1) or title.group(2)).strip()
        if not 1 <= len(keyword) <= 100:
            return None
        if detail and re.search(r'첫\s*번째|첫째', q):
            return TaskSpec(frozenset({'search_by_title','get_report_detail'}), keyword=keyword, first_detail=True)
        if not detail and not rag:
            return TaskSpec(frozenset({'search_by_title'}), keyword=keyword)
        return None
    if count and not (ids or detail or status or title or rag):
        return TaskSpec(frozenset({'count_reports_by_category'}))
    if detail and len(ids) == 1 and not (count or status or title):
        return TaskSpec(frozenset({'get_report_detail'}), ids)
    if status and len(ids) == 1 and not (count or detail or title):
        return TaskSpec(frozenset({'lookup_status','rag_search'} if rag else {'lookup_status'}), ids)
    if rag and not (count or detail or status or title or '제목에' in q):
        return TaskSpec(frozenset({'rag_search'}), ids)
    return None


# [업무 범위] 선행 Tool 결과에서 확인한 ID만 상세 조회에 사용. 접근 권한 관리 자체는 아니다.
class RequestScope:
    def __init__(self, spec, category):
        self.spec = spec
        self.category = category
        self.first_id = None

    def refresh(self, observed):
        # 다음 모델 호출 전에 이미 반환된 ToolMessage + Ledger만 사용한다.
        # 같은 batch에서 title Tool이 먼저 끝나도 detail의 ID 허용 범위는 바뀌지 않는다.
        if not self.spec.first_detail:
            return
        for item in observed:
            if item['name'] == 'search_by_title' and item['result']['status'] == 'found':
                candidate = item['result']['rows'][0]['report_id']
                if self.first_id is None:
                    self.first_id = candidate
                elif self.first_id != candidate:
                    # 반복 조회에서 첫 결과가 바뀌면 서로 다른 대상의 결과를 합치지 않는다.
                    raise ServiceError('TOOL_CONTRACT_ERROR', 'title_target_changed')

    def allows(self, name, args):
        if name not in self.spec.required:
            return False
        cat = args.get('category_code')
        if self.category is not None and cat not in (None, self.category):
            return False
        # SQL Tool의 범위는 API에서 지정한 Category와 일치해야 한다.
        if name != 'rag_search' and self.category is None and cat is not None:
            return False
        if name == 'search_by_title':
            return args['keyword'] == self.spec.keyword
        if name in ('lookup_status','get_report_detail'):
            rid = args['report_id']
            if self.spec.first_detail:
                return self.first_id is not None and rid == self.first_id
            return rid in self.spec.ids
        return True
