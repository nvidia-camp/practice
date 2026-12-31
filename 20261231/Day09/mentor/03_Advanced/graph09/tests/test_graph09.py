"""5교시 · 모의 호출만으로 업무 분기와 호출 횟수를 검증합니다.

난이도 폴더에서 실행
  python -m pytest -q           전체 검사
  python -m pytest -q -k tc03   TC-03만 검사
"""
from datetime import date, timedelta
from importlib import import_module
from pathlib import Path
import sys
from unittest.mock import Mock

import pytest

# 각 난이도의 실행 파일과 동일한 패키지를 불러옵니다.
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "tests" else HERE
# 여러 난이도의 파일 이름이 같으므로 반드시 한 난이도씩 수집합니다.
# 상위 폴더에서 실행한 경우 잘못된 모듈을 재사용하기 전에 위치를 안내합니다.
if (Path.cwd() / "01_Basic").is_dir() or (Path.cwd() / "mentee" / "01_Basic").is_dir():
    pytest.exit("먼저 원하는 난이도 폴더로 이동하세요. 예시 · cd 01_Basic 후 python -m pytest -q", returncode=2)
sys.path.insert(0, str(ROOT))
from adapters.demo import fake_power, fake_report, sample_days
from adapters.live import CallFailure, report_http

# 숫자로 시작하는 파일 이름도 모듈명 문자열로 읽을 수 있습니다.
build_graph = import_module("graph").build_graph


def run(graph, task, **fields):
    # 별도의 업무 요청은 빈 trace에서 시작합니다.
    return graph.invoke({"task": task, "trace": [], **fields}, config={"recursion_limit": 20})


def forbidden(*args, **kwargs):
    raise AssertionError("선택하지 않은 업무를 호출했습니다.")


def test_tc01_normal_power():
    power = Mock(side_effect=fake_power)
    days = sample_days()
    out = run(build_graph(forbidden, power), "power", days=days)
    power.assert_called_once_with(days)
    assert out["status"] == "ok" and out["attempts"] == 1
    assert out["trace"] == ["prepare", "power", "verify", "finalize"]
    assert out["result"] == fake_power(days)
    assert "2020-01-29" in out["answer"] and "GWh" in out["answer"]


def test_tc02_reject_27_days_before_call():
    out = run(build_graph(forbidden, forbidden), "power", days=sample_days()[:-1])
    assert out["status"] == "failed" and out["attempts"] == 0
    assert out["trace"] == ["prepare", "unsupported", "verify", "finalize"]


def test_tc03_retry_then_success():
    days = sample_days()
    # side_effect에 목록을 주면 첫 호출에서 예외가 발생하고 다음 호출은 예측 사전을 돌려줍니다.
    power = Mock(side_effect=[CallFailure("timeout", retryable=True), fake_power(days)])
    out = run(build_graph(forbidden, power), "power", days=days)
    assert out["status"] == "ok" and not out["error"]
    assert power.call_count == out["attempts"] == 2
    assert out["trace"] == ["prepare", "power", "verify", "power", "verify", "finalize"]


def test_tc04_limit_reached():
    power = Mock(side_effect=CallFailure("unavailable", retryable=True))
    out = run(build_graph(forbidden, power), "power", days=sample_days())
    assert out["status"] == "failed" and out["error"] == "unavailable"
    assert out["attempts"] == power.call_count == out["trace"].count("power") == 2
    assert out["trace"][-1] == "finalize"


def test_tc05_report_never_retries():
    # 내부 Agent가 별도 호출 한도를 관리하므로 일시 오류여도 바깥 Graph는 반복하지 않습니다.
    report = Mock(side_effect=CallFailure("report_failure", retryable=True))
    out = run(build_graph(report, forbidden), "report", query="  보고서 조회 요청  ")
    report.assert_called_once_with("보고서 조회 요청")
    assert out["status"] == "failed" and out["attempts"] == 1
    assert out["trace"] == ["prepare", "report", "verify", "finalize"]


def test_tc06_independent_runs():
    graph = build_graph(fake_report, forbidden)
    first = run(graph, "help")
    second = run(graph, "report", query="보고서 조회 요청")
    assert first["trace"] == ["prepare", "help", "verify", "finalize"]
    assert second["trace"] == ["prepare", "report", "verify", "finalize"]
    assert first["attempts"] == 0 and second["attempts"] == 1
    assert first["status"] == second["status"] == "ok"
    assert second["answer"] == second["result"]["answer"]


def test_tc07_unsupported():
    out = run(build_graph(forbidden, forbidden), "weather")
    assert out["status"] == "failed" and out["attempts"] == 0
    assert out["error"] == "invalid_or_unsupported"
    assert out["trace"] == ["prepare", "unsupported", "verify", "finalize"]


@pytest.mark.parametrize("bad", [
    {"unit": "kWh"}, {"date": "2020-01-28"}, {"value": float("nan")},
    {"value": True}, {"model": ""}, {"task": "report"},
])
def test_tc08_malformed_power_response(bad):
    days = sample_days()
    power = Mock(return_value={**fake_power(days), **bad})
    out = run(build_graph(forbidden, power), "power", days=days)
    # attempts는 노드가 기록한 횟수입니다. 모의 함수의 call_count와 대조하면 중복 호출도 드러납니다.
    # HTTP 200이어도 단위, 날짜, 값 중 하나가 잘못되면 예측을 전달할 수 없습니다.
    # 기록된 횟수와 실제 호출을 따로 확인해야 잘못된 카운터도 잡아냅니다.
    assert out["status"] == "failed" and out["error"] == "power_contract"
    assert out["attempts"] == power.call_count == 1
    assert out["trace"].count("power") == 1


@pytest.mark.parametrize("value", [0, -1, 100001, True, float("inf"), None, "10.0"])
def test_bad_consumption_never_reaches_tool(value):
    days = sample_days()
    days[7]["gwh"] = value
    out = run(build_graph(forbidden, forbidden), "power", days=days)
    assert out["status"] == "failed" and out["attempts"] == 0


def test_date_gap():
    days = sample_days()
    days[2]["date"] = days[1]["date"]
    out = run(build_graph(forbidden, forbidden), "power", days=days)
    assert out["attempts"] == 0 and out["status"] == "failed"


def test_permanent_error():
    power = Mock(side_effect=CallFailure("bad_request"))
    out = run(build_graph(forbidden, power), "power", days=sample_days())
    assert out["status"] == "failed" and out["attempts"] == power.call_count == 1


@pytest.mark.parametrize("q", ["  ", "가" * 4, "가" * 1001])
def test_bad_report_query(q):
    out = run(build_graph(forbidden, forbidden), "report", query=q)
    assert out["status"] == "failed" and out["attempts"] == 0


@pytest.mark.parametrize("patch", [{"status": "insufficient_evidence"}, {"status": "incomplete"},
                                   {"answer": "  "}, {"tool_trace": None}, {"sources": None}])
def test_incomplete_report(patch):
    report = Mock(return_value={**fake_report(""), **patch})
    out = run(build_graph(report, forbidden), "report", query="보고서 조회 요청")
    assert out["status"] == "failed" and report.call_count == 1


def test_no_live_report_without_permission(monkeypatch):
    # 실제 시스템 설정과 무관하게 승인 변수가 없을 때의 동작만 확인합니다.
    monkeypatch.delenv("ALLOW_REPORT_LIVE", raising=False)
    with pytest.raises(CallFailure) as error:
        report_http("보고서 조회 요청")
    assert error.value.code == "report_live_disabled"


# 보완 검사 6건. TC-08의 검증문을 바꾸더라도 아래 결과는 별도로 확인합니다.
@pytest.mark.parametrize("length", [5, 1000])
def test_report_accepted_at_limits(length):
    # 양 끝의 공백을 제거한 후 5자부터 1000자까지의 질문을 받아야 합니다.
    question = "가" * length
    report = Mock(side_effect=fake_report)
    out = run(build_graph(report, forbidden), "report", query=f"  {question}  ")
    report.assert_called_once_with(question)
    assert out["status"] == "ok" and out["attempts"] == 1


def test_unrepresentable_next_day():
    # 입력이 28일이어도 마지막 날짜의 다음 날을 나타낼 수 없으면 호출을 막습니다.
    days = [{"date": (date.max - timedelta(days=i)).isoformat(), "gwh": 1.0}
            for i in range(27, -1, -1)]
    out = run(build_graph(forbidden, forbidden), "power", days=days)
    assert out["attempts"] == 0 and out["status"] == "failed"
    assert out["trace"] == ["prepare", "unsupported", "verify", "finalize"]


def test_report_without_answer_or_evidence_fields():
    # 완료 표지만 있는 보고서는 응답 계약을 충족하지 못합니다.
    report = Mock(return_value={"status": "completed"})
    out = run(build_graph(report, forbidden), "report", query="보고서 조회 요청")
    assert out["status"] == "failed" and out["error"] == "report_contract"
    assert out["attempts"] == report.call_count == 1


@pytest.mark.parametrize("bad", [{"unit": "kWh"}, {"model": "  "}])
def test_independent_power_response_checks(bad):
    # 정상적으로 전송된 결과라도 단위가 다르거나 모델명이 비어 있으면 거절합니다.
    days = sample_days()
    power = Mock(return_value={**fake_power(days), **bad})
    out = run(build_graph(forbidden, power), "power", days=days)
    assert (out["status"], out["error"]) == ("failed", "power_contract")
    assert out["attempts"] == power.call_count == 1
    assert out["trace"] == ["prepare", "power", "verify", "finalize"]
