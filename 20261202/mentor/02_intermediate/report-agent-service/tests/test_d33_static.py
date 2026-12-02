from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app
from tools.check_changes import inspect,ROOT

def test_allowed_changes():
    assert inspect()['status']=='passed'

def test_static_and_schema_without_runtime():
    def forbidden():raise AssertionError('static must not instantiate Runtime')
    with TestClient(create_app(forbidden)) as c:
        for path,mime,file in [('/','text/html','index.html'),('/static/styles.css','text/css','styles.css'),('/static/app.js','javascript','app.js')]:
            r=c.get(path);assert r.status_code==200 and mime in r.headers['content-type']
            assert r.content==(ROOT/'app/static'/file).read_bytes()
        for path in ['/.env','/static/.env','/static/../.env','/static/../agent.py','/static/agent.py']:
            assert c.get(path).status_code==404
        spec=c.get('/openapi.json').json();assert '/api/v1/agent/ask' in spec['paths'] and '/api/v1/rag/ask' in spec['paths']
        assert c.post('/api/v1/agent/ask',json={'question':''}).status_code==422
