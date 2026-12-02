from threading import Thread
from pathlib import Path
import httpx,pytest
from tools.fixture_server import FixtureServer,CASES

@pytest.fixture
def fixture_http(tmp_path):
    static=tmp_path/'app/static';static.mkdir(parents=True);(static/'index.html').write_text('test');(tmp_path/'.env').write_text('test secret')
    with FixtureServer(('127.0.0.1',0),root=tmp_path,delay=0) as server:
        t=Thread(target=lambda:server.serve_forever(poll_interval=.03),daemon=True);t.start()
        try:
            with httpx.Client(base_url=f'http://127.0.0.1:{server.server_port}',timeout=3,trust_env=False) as c:yield c
        finally:server.shutdown();t.join()

def test_fixture_isolated(fixture_http):
    c=fixture_http
    assert c.get('/').text=='test'
    assert c.get('/.env').status_code==404
    assert c.get('/health').status_code==404
    assert c.post('/api/v1/rag/ask',json={}).status_code==404
    assert c.get('/__cases').status_code==200

@pytest.mark.parametrize('case_id',list(CASES))
def test_transport(case_id,fixture_http):
    c=fixture_http;f=CASES[case_id]
    assert c.post('/__select',json={'case':case_id}).status_code==303
    payload={'question':f['question'],'category_code':f.get('category_code')}
    if f['http']==0 or f.get('bodyfail'):
        with pytest.raises(httpx.TransportError):c.post('/api/v1/agent/ask',json=payload)
    else:
        r=c.post('/api/v1/agent/ask',json=payload);assert r.status_code==f['http'];assert r.headers['X-Day33-Mode']=='fixture'
        if f.get('badjson'):assert 'text/html' in r.headers['content-type']
        else:assert r.json()==f['data']
    record=c.get('/__last').json();assert record['calls']==1 and record['last']['payload_matches']

def test_mismatch(fixture_http):
    c=fixture_http;assert c.post('/api/v1/agent/ask',json={'question':'다른 질문','category_code':None}).status_code==422
    assert not c.get('/__last').json()['last']['payload_matches']
