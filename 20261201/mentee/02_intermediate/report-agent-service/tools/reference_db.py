"""Live 검증 전용 읽기 전용 SELECT. 서비스 메서드를 그대로 재호출하는 대신 결과를 독립 대조한다."""
from sqlalchemy import text
from app.db.repository import FRESH
from app.core.settings import MODEL
from app.services.validator import check_tool_output

def expected_sql(repo,name,args,category):
    # 테스트용 repo는 DB가 없으므로 호출자가 fixture 기대 결과를 사용한다.
    with repo.db.read() as conn:
        if name=='search_by_title':
            # SQL에서 필터링하고 정렬한 목록을 읽은 후 Python에서 limit을 적용한다.
            rows=[dict(x) for x in conn.execute(text('''SELECT report_id,title,category_code FROM public.report_read_view
                WHERE position(lower(:keyword) in lower(title)) > 0
                AND (CAST(:cat AS text) IS NULL OR category_code=:cat) ORDER BY report_id'''),
                {'keyword':args['keyword'],'cat':category}).mappings()][:args['limit']]
            raw={'status':'found' if rows else 'not_found','keyword':args['keyword'],'rows':rows}
        elif name=='get_report_detail':
            row=conn.execute(text('''SELECT report_id,title,category_code,revision,content FROM public.report_read_view
                WHERE report_id=:rid AND (CAST(:cat AS text) IS NULL OR category_code=:cat)'''),{'rid':args['report_id'],'cat':category}).mappings().one_or_none()
            detail=None if row is None else {**{k:row[k] for k in ('report_id','title','category_code','revision')},'content_preview':row['content'][:3000],'truncated':len(row['content'])>3000}
            raw={'status':'found' if detail is not None else 'not_found','report_id':args['report_id'],'row':detail}
        elif name=='count_reports_by_category':
            rows=[dict(x) for x in conn.execute(text('''SELECT c.code AS category_code,
                (SELECT count(*) FROM public.reports r WHERE r.category_id=c.category_id) AS report_count
                FROM public.report_categories c WHERE (CAST(:cat AS text) IS NULL OR c.code=:cat) ORDER BY c.code'''),{'cat':category}).mappings()]
            raw={'status':'found','rows':rows}
        elif name=='lookup_status':
            row=conn.execute(text('''SELECT r.report_id,c.code AS category_code,r.index_status,r.revision,
                EXISTS(SELECT 1 FROM public.report_embeddings e WHERE e.report_id=r.report_id AND '''+FRESH+''') AS embedding_fresh
                FROM public.reports r JOIN public.report_categories c ON c.category_id=r.category_id
                WHERE r.report_id=:rid AND (CAST(:cat AS text) IS NULL OR c.code=:cat)'''),{'rid':args['report_id'],'model':MODEL,'cat':category}).mappings().one_or_none()
            raw={'status':'not_found','report_id':args['report_id']} if row is None else {'status':'found',**dict(row)}
        else:raise ValueError('unknown_reference_tool')
    return check_tool_output(name,raw)
