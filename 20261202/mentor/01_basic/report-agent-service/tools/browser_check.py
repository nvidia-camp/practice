"""선택 강사용 검사: 실제 브라우저 JS + FastAPI TestClient 메모리 Fixture.
실제 DB/GPU/LLM/네트워크 transport 검증은 아니다. Playwright 설치 환경에서만 실행.
"""
import argparse
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright, expect
from tools.demo_server import make_demo_app
from tools.common import save


def run(chromium=None):
    base='http://d33-fixture.test'; checks=[]; errors=[]; requests=[]
    with TestClient(make_demo_app(),base_url=base) as client, sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=chromium,args=['--no-sandbox'])
        context=browser.new_context(viewport={'width':1366,'height':900})
        page=context.new_page();page.on('pageerror',lambda e:errors.append(type(e).__name__))
        page.on('dialog',lambda d:d.accept())
        # 브라우저 네트워크 접근이 제한된 QA에서도 실제 DOM/JS를 실행한다.
        # fetch 전송만 TestClient로 연결하여 동일 FastAPI 라우터를 사용한다.
        def bridge(url,options):
            if not url.startswith('/') or url.startswith('//'):
                raise ValueError('relative API URL only')
            method=options.get('method','GET')
            res=client.request(method,url,headers=options.get('headers',{}),content=options.get('body'))
            requests.append((method,url,res.status_code))
            return {'status':res.status_code,'body':res.text,'headers':{'content-type':res.headers.get('content-type','application/json'),'X-Day33-Mode':'fixture'}}
        page.expose_function('fixtureTransport',bridge)
        html=client.get('/').text;css=client.get('/static/styles.css').text;js=client.get('/static/app.js').text
        html=html.replace('<link rel="stylesheet" href="/static/styles.css">','<style>'+css+'</style>').replace('<script src="/static/app.js" defer></script>','')
        shim="""<script>window.fetch=async (url,options={})=>{const r=await window.fixtureTransport(url,options);return new Response(r.body,{status:r.status,headers:r.headers});};</script>"""
        page.set_content(html.replace('</body>',shim+'<script>'+js+'</script></body>'))
        expect(page.locator('#report-rows')).to_contain_text('63')
        expect(page.locator('#mode')).to_contain_text('FIXTURE')
        page.locator('#report-rows button').first.click()
        expect(page.locator('#detail-title')).to_contain_text('63');expect(page.locator('#edit-report')).to_be_disabled();expect(page.locator('#delete-report')).to_be_disabled()
        checks.append('existing_read_only')
        page.locator('#new-report').click();page.locator('#title').fill('브라우저 통합 실습')
        page.locator('#content').fill('교육용 문서 내용이며 수정 전 데이터입니다.')
        page.locator('#overview').fill('검색용 개요: 브라우저 통합 실습 데이터입니다.')
        page.locator('#field-work_date').fill('2026-12-02');page.locator('#field-progress').fill('API 연동 확인')
        page.locator('#save-report').click();expect(page.locator('#detail-title')).to_contain_text('브라우저 통합 실습')
        expect(page.locator('#detail-meta')).to_contain_text('Revision 1 · Index pending · Fresh false')
        expect(page.locator('#report-rows')).to_contain_text('브라우저 통합 실습')
        rid=int(page.locator('#detail-title').inner_text().split(' · ')[0]);checks.append('create_and_list')
        page.locator('#index-report').click();expect(page.locator('#detail-meta')).to_contain_text('Revision 1 · Index ready · Fresh true');checks.append('index_v1')
        page.locator('#ask-report').click();page.locator('#ai-mode').select_option('rag');page.locator('#send').click()
        expect(page.locator('#notice')).to_have_attribute('data-state','completed');expect(page.locator('#sources')).to_contain_text(f'RPT-{rid}');checks.append('direct_rag_v1')
        page.locator('[data-panel="reports-panel"]').click();page.locator('#edit-report').click();page.locator('#content').fill('교육용 문서 내용이며 수정 후 데이터입니다.')
        page.locator('#overview').fill('검색용 개요: 수정 후 문서의 내용입니다.')
        page.locator('#save-report').click();expect(page.locator('#detail-meta')).to_contain_text('Revision 2 · Index pending · Fresh false');checks.append('update_and_invalidate')
        page.locator('#ask-report').click();page.locator('#send').click();expect(page.locator('#notice')).to_have_attribute('data-state','insufficient_evidence');checks.append('stale_rag_excluded')
        page.locator('[data-panel="reports-panel"]').click();page.locator('#index-report').click();expect(page.locator('#detail-meta')).to_contain_text('Revision 2 · Index ready · Fresh true');checks.append('reindex_v2')
        page.locator('#ask-report').click();page.locator('#send').click();expect(page.locator('#notice')).to_have_attribute('data-state','completed');expect(page.locator('#sources')).to_contain_text(f'RPT-{rid}');checks.append('direct_rag_v2')
        page.locator('#example-count').click();page.locator('#send').click();expect(page.locator('#notice')).to_have_attribute('data-state','completed');expect(page.locator('#trace')).to_contain_text('count_reports_by_category');checks.append('agent_count_fixture')
        page.locator('[data-panel="reports-panel"]').click();page.locator('#delete-report').click();expect(page.locator('#report-notice')).to_contain_text('삭제 완료');expect(page.locator('#detail')).to_be_hidden();expect(page.locator('#report-rows')).not_to_contain_text('브라우저 통합 실습');assert client.get(f'/api/v1/reports/{rid}').status_code==404;checks.append('delete_and_refresh')
        assert not errors,errors
        assert all(any(m==method and url.startswith(path) for m,url,_ in requests) for method,path in [('POST','/api/v1/reports'),('PUT',f'/api/v1/reports/{rid}'),('DELETE',f'/api/v1/reports/{rid}'),('POST','/api/v1/rag/ask'),('POST','/api/v1/agent/ask')])
        browser.close()
    return {'mode':'browser_fastapi_memory_fixture','status':'passed','results':[{'case':c,'status':'passed'} for c in checks]}


def main():
    p=argparse.ArgumentParser();p.add_argument('--chromium');a=p.parse_args()
    r=run(a.chromium);save('reference_browser.json',r);print(len(r['results']),'checks passed')
if __name__=='__main__':main()
