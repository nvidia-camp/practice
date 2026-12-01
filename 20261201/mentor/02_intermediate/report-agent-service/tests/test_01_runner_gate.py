"""실제 유료 요청은 Fixture 실패/skip 시 실행하지 않는다."""
import json
import pytest
from tools import run_lab

@pytest.mark.parametrize('state',['failed','incomplete'])
def test_live_gate(monkeypatch,tmp_path,state):
    monkeypatch.setattr(run_lab,'check_todos',lambda _:None)
    monkeypatch.setattr(run_lab,'offline',lambda _: {'mode':'fixture_tests','status':state})
    monkeypatch.setattr(run_lab,'live',lambda *_: pytest.fail('live must not run'))
    def save(name,value):
        (tmp_path/name).write_text(json.dumps(value))
    monkeypatch.setattr(run_lab,'save',save)
    assert run_lab.main(['04','--live','--allow-paid-llm'])==1
    assert json.loads((tmp_path/'lab_04_live.json').read_text())['status']==state

def test_paid_flag_before_live(monkeypatch):
    monkeypatch.setattr(run_lab,'check_todos',lambda _:None)
    monkeypatch.setattr(run_lab,'offline',lambda _:pytest.fail('no work without opt-in'))
    monkeypatch.setattr(run_lab,'save',lambda *_:None)
    assert run_lab.main(['04','--live'])==1
