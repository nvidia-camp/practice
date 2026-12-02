import pytest
from concurrent.futures import ThreadPoolExecutor
from app.services.metrics import Meter
from app.services.errors import ServiceError
from tools.verify import execution_budget
from tests.helpers import settings

def test_call_limit_and_student_verifier():
    cfg=settings();m=Meter(cfg)
    for _ in range(cfg.max_tool_calls):m.reserve('tool')
    assert execution_budget(m,cfg)['tool_calls']==2
    with pytest.raises(ServiceError):m.reserve('tool')
    with pytest.raises(ServiceError):m.reserve('model')
    assert m.model_calls==0

def test_model_budget_includes_nested_reservations():
    cfg=settings();m=Meter(cfg)
    for _ in range(4):m.reserve('model')
    with pytest.raises(ServiceError):m.reserve('model')
    assert execution_budget(m,cfg)['model_calls']==4

def test_parallel_reserve_is_bounded():
    m=Meter(settings())
    def reserve(i):
        try:m.reserve('tool');return True
        except ServiceError:return False
    with ThreadPoolExecutor(max_workers=8) as pool:assert sum(pool.map(reserve,range(10)))==2
    assert m.fatal.code=='EXECUTION_LIMIT'

def test_duplicate_ledger_id():
    m=Meter(settings());m.save_tool('c','x',{},{});
    with pytest.raises(ServiceError):m.save_tool('c','x',{}, {})


@pytest.mark.parametrize('error,status,code,reason',[
    (TimeoutError('secret'),504,'LLM_TIMEOUT','timeout'),
    (type('AuthenticationError',(Exception,),{})('secret'),503,'LLM_UNAVAILABLE','authentication'),
    (type('RateLimitError',(Exception,),{})('secret'),503,'LLM_UNAVAILABLE','rate_limit'),
])
def test_llm_failure_envelope(error,status,code,reason):
    from app.services.errors import llm_error
    exc=llm_error(error)
    assert (exc.http_status,exc.code,exc.reason)==(status,code,reason)
    assert 'secret' not in str(exc.envelope())
