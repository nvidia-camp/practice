import json
from pathlib import Path
import pytest
from app.schemas.agent import AskRequest,AskResponse
from app.schemas.rag import RagAskRequest
from tools.fixture_server import CASES
ROOT=Path(__file__).resolve().parents[1]

@pytest.mark.parametrize('case_id',['rag','status','title','detail','count','seq','compound','empty','reject','partial','xss','bigint','bodyfail','falseflag','truncated','category_count'])
def test_fixture_schema(case_id):
    c=CASES[case_id];AskRequest(question=c['question'],category_code=c.get('category_code'))
    AskResponse.model_validate(c['data'])

def test_malformed_fixture():
    with pytest.raises(Exception):AskResponse.model_validate(CASES['badshape']['data'])

def test_context_matches_actual_contract():
    data=json.loads((ROOT/'prompts/context.json').read_text(encoding='utf-8'))
    assert data['AskRequest']==AskRequest.model_json_schema()
    assert data['AskResponse']==AskResponse.model_json_schema()
    assert len(json.loads((ROOT/'fixtures/ui_cases.json').read_text(encoding='utf-8')))==21
    assert len(CASES)==24

def test_question_limits():
    AskRequest(question='a'*1000)
    with pytest.raises(Exception):AskRequest(question='a'*1001)
    with pytest.raises(Exception):RagAskRequest(question='a'*301)
    with pytest.raises(Exception):AskRequest(question='정상 질문입니다',category_code='')
