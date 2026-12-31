"""모의 함수로 업무 분기와 재시도 경로를 검증한다."""
from app.agent import build_graph
from app.tools.power_tool import fake_power, sample_days
from app.tools.report_tool import fake_report
from app.services.errors import CallFailure

def run(graph, task, **fields):
    return graph.invoke({"task": task, "trace": [], **fields}, config={"recursion_limit": 20})

def test_power_path():
    g = build_graph(fake_report, fake_power)
    out = run(g, "power", days=sample_days())
    assert out["status"] == "ok"
    assert out["attempts"] == 1
    assert out["trace"] == ["prepare", "power", "verify", "finalize"]

def test_invalid_input():
    def must_not_call(*args):
        raise AssertionError("잘못된 입력에 Tool 호출 금지")
    g = build_graph(must_not_call, must_not_call)
    out = run(g, "power", days=sample_days()[:-1])
    assert out["status"] == "failed"
    assert out["attempts"] == 0
    assert "power" not in out["trace"]

def test_retry_then_success():
    calls = []
    def simulated(days):
        calls.append(1)
        if len(calls) == 1:
            raise CallFailure("simulated_timeout", retryable=True)
        return fake_power(days)
    out = run(build_graph(fake_report, simulated), "power", days=sample_days())
    assert out["status"] == "ok" and out["attempts"] == 2
    assert out["trace"].count("power") == 2 and len(calls) == 2

def test_retry_limit():
    def always_fail(days):
        raise CallFailure("simulated_timeout", retryable=True)
    out = run(build_graph(fake_report, always_fail), "power", days=sample_days())
    assert out["status"] == "failed"
    assert out["attempts"] == 2 and out["trace"].count("power") == 2

def test_report_never_retries():
    def error(query):
        raise CallFailure("simulated_report_error", retryable=True)
    out = run(build_graph(error, fake_power), "report", query="보고서 조회 요청")
    assert out["status"] == "failed" and out["attempts"] == 1
    assert out["trace"].count("report") == 1

def test_independent_runs():
    graph = build_graph(fake_report, fake_power)
    a = run(graph, "help")
    b = run(graph, "report", query="보고서 조회 요청")
    assert a["trace"] == ["prepare", "help", "verify", "finalize"]
    assert b["trace"] == ["prepare", "report", "verify", "finalize"]
