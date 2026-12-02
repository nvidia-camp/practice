import json, shutil
from pathlib import Path
from uuid import uuid4
import pytest
import httpx
from tools.common import ROOT
from tools.check_changes import inspect
from tools.record_capture import FILES, record, check_record, check_served_ui
from app.services.errors import ServiceError
from tests.test_08_verification import count_response

@pytest.fixture
def project(tmp_path):
    # 실습 복사본. 보호 파일/manifest/현재 UI를 같이 복사하며 실제 DB·LLM을 호출하지 않는다.
    dest=tmp_path/'project'
    shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','outputs','.env'))
    return dest

def mock_client(root,stale=False,fixture=False):
    def handler(req):
        data=(root/FILES[req.url.path]).read_bytes()
        if stale and req.url.path=='/static/app.js':data+=b'//old'
        return httpx.Response(200,content=data,headers={'X-Day33-Mode':'fixture'} if fixture else {})
    return httpx.Client(base_url='http://test',transport=httpx.MockTransport(handler))

@pytest.mark.parametrize('name',['tools/live_check.py','tests/test_d33_contract.py','fixtures/ui_cases.json','docs/base_main.txt','prompts/context.json'])
def test_modified_support_file(project,name):
    with (project/name).open('ab') as f:f.write(b'\n#changed')
    assert inspect(project,baseline=True)['status']=='failed'

@pytest.mark.parametrize('name',['app/static/key.txt','tools/new.py','tests/new.py','package.json'])
def test_unapproved_new_file(project,name):
    file=project/name;file.parent.mkdir(parents=True,exist_ok=True);file.write_text('unexpected')
    assert inspect(project,baseline=True)['status']=='failed'

def test_valid_approved_project(project):
    assert inspect(project,baseline=True)['status']=='passed'

# 아래 테스트는 UI가 생성된 실습 04 이후에 실행한다.
@pytest.mark.parametrize('stale,fixture',[(True,False),(False,True)])
def test_wrong_served_ui(project,stale,fixture):
    with mock_client(project,stale,fixture) as c,pytest.raises(ServiceError):check_served_ui(c,project)

def test_record_and_reuse(project):
    output=project/'outputs';path=output/'live'/'T05.json';path.parent.mkdir(parents=True)
    _,raw=count_response();raw['request_id']=str(uuid4());path.write_text(json.dumps(raw),encoding='utf-8')
    with pytest.raises(ServiceError):check_record('T05',63,'RAG',output,project)
    with mock_client(project) as c:record('T05',63,'RAG',output,project,c)
    assert check_record('T05',63,'RAG',output,project)==raw
    with pytest.raises(ServiceError):check_record('T05',64,'RAG',output,project)
    original=path.read_bytes();path.write_bytes(original+b' ')
    with pytest.raises(ServiceError):check_record('T05',63,'RAG',output,project)
    path.write_bytes(original)
    js=project/'app/static/app.js';js.write_bytes(js.read_bytes()+b'\n//edited')
    with pytest.raises(ServiceError):check_record('T05',63,'RAG',output,project)
