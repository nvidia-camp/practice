import pytest
from pydantic import ValidationError
from app.schemas.tool_inputs import TitleSearchInput, DetailInput, CountInput, INPUTS

@pytest.mark.parametrize('keyword',['RAG',' 내용 ','%_','RPT-0'])
def test_valid_title(keyword):
    assert TitleSearchInput(keyword=keyword).keyword==keyword.strip()

@pytest.mark.parametrize('data',[{'keyword':''},{'keyword':' '*5},{'keyword':'a'*101},{'keyword':True},{'keyword':'a','limit':0},{'keyword':'a','limit':6},{'keyword':'a','limit':True},{'keyword':'a','limit':'3'},{'keyword':'a','category_code':'OTHER'},{'keyword':'a','sql':'SELECT 1'},{'keyword':'a','tool_call_id':'fake'}])
def test_invalid_title(data):
    with pytest.raises(ValidationError):TitleSearchInput.model_validate(data)

@pytest.mark.parametrize('rid',[0,-1,True,'63',9223372036854775808])
def test_invalid_detail(rid):
    with pytest.raises(ValidationError):DetailInput(report_id=rid)

def test_input_registry():
    assert len(INPUTS)==5 and DetailInput(report_id=63).report_id==63
    assert CountInput().category_code is None
