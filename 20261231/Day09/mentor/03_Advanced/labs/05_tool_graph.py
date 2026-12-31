"""5교시 Advanced | 응답 검증과 실패 상태까지 처리하는 업무별 Node. (교안 48~59쪽 · 1단계)

python labs/05_tool_graph.py                 모의 연결, 실패 경로 검증
python labs/05_tool_graph.py --live-power    Day08 실제 API와 Tool 비교
python labs/05_tool_graph.py --live-report   승인된 보고서 Agent에 1회 요청
두 옵션을 함께 지정할 수도 있습니다. 오류 검증에서는 모의 호출자만 사용합니다.
"""
from pathlib import Path
import sys
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
import httpx

# graph09의 공용 모듈을 labs에서도 불러올 수 있도록 경로를 추가합니다.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "graph09"))
from adapters.lesson5 import (fake_report, forecast_power, options, prepare_power,
                              run, select_report, valid_prediction)
from adapters.live import CallFailure, valid_days


class State(TypedDict, total=False):
    task: str
    days: list[dict]
    query: str
    result: dict
    status: str
    error: str
    trace: list[str]


def choose(state: State) -> str:
    task = state.get("task")
    query = state.get("query")
    # schema가 TypedDict여도 외부에서 받은 값은 별도 검사가 필요합니다.
    if task == "power" and valid_days(state.get("days")):
        return "power"
    if task == "report" and isinstance(query, str) and 5 <= len(query.strip()) <= 1000:
        return "report"
    return "unsupported"


def valid_report(result) -> bool:
    # status가 completed여도 sources가 누락된 응답은 형식 검사에서 거절합니다.
    # and의 앞 조건이 거짓이면 뒤의 검사를 생략하므로 잘못된 자료형에 메서드를 호출할 일이 없습니다.
    return (isinstance(result, dict)
            and result.get("status") in ("completed", "incomplete", "insufficient_evidence")
            and isinstance(result.get("answer"), str) and bool(result["answer"].strip())
            and isinstance(result.get("sources"), list) and isinstance(result.get("tool_trace"), list))


def failure(node: str, code: str) -> dict:
    # 실패하면 result를 비워 이전 값을 현재 요청의 결과로 읽지 않게 합니다.
    return {"status": "failed", "result": {}, "error": code, "trace": [node]}


def build_graph(power_tool, report_call):
    def power(state: State) -> dict:
        days = state["days"]
        try:
            # 해설 20261231-A-05-01 · 전력 Tool을 한 번 실행하고 응답 규격 검사
            # 도구가 정상적으로 반환해도 예측일이나 단위가 틀릴 수 있다. valid_prediction은 결과를 원래 입력과 대조한다.
            # 예를 들어 kWh로 돌아온 값을 GWh로 표시하면 규모가 달라진다. power_contract로 처리해 잘못된 수치를 내보내지 않는다.
            # BEGIN 20261231-A-05-01
            result = power_tool.invoke({"days": days})
            if not valid_prediction(result, days):
                raise CallFailure("power_contract")
            # END 20261231-A-05-01
        except CallFailure as exc:
            return failure("power", exc.code)
        except (httpx.HTTPError, ValueError):
            # 이 그래프는 도구를 한 번 호출한 뒤 응답을 검사합니다.
            # 재시도 여부는 다음 통합 예제에서 after_verify가 결정합니다.
            return failure("power", "power_http_or_json")
        return {"status": "ok", "result": result, "error": "", "trace": ["power"]}

    def report(state: State) -> dict:
        try:
            # 해설 20261231-A-05-02 · 기존 Agent에 한 번 위임하고 불완전한 응답을 구분
            # 응답 형식이 깨졌다면 report_contract로 처리한다. 형식은 맞아도 근거가 부족하면 insufficient_evidence를 그대로 남긴다.
            # 두 경우 모두 기존 Agent를 다시 부르지 않는다. 오류 코드를 구분해 두면 응답 규격을 고칠지 근거를 보강할지 판단할 수 있다.
            # BEGIN 20261231-A-05-02
            result = report_call(state["query"].strip())
            if not valid_report(result):
                raise CallFailure("report_contract")
            if result["status"] != "completed":
                return failure("report", result["status"])
            # END 20261231-A-05-02
        except CallFailure as exc:
            # 오류 코드를 남기고 END로 이동합니다. 예외 본문은 출력하지 않습니다.
            return failure("report", exc.code)
        return {"status": "ok", "result": result, "error": "", "trace": ["report"]}

    def unsupported(state: State) -> dict:
        return failure("unsupported", "invalid_input")

    builder = StateGraph(State)
    builder.add_node("power", power)
    builder.add_node("report", report)
    builder.add_node("unsupported", unsupported)
    # 이름이 대응되는 경로 사전을 반복해서 사용하면 경로 추가 시 누락을 줄일 수 있습니다.
    paths = {"power": "power", "report": "report", "unsupported": "unsupported"}
    builder.add_conditional_edges(START, choose, paths)
    for name in paths:
        builder.add_edge(name, END)
    return builder.compile()


def verify_failures(days, question):
    """모의 호출자를 주입하여 외부 시스템 없이 응답 오류를 재현합니다."""
    calls = []

    def unavailable(query):
        calls.append("report")
        raise CallFailure("report_unavailable", retryable=True)

    graph = build_graph(forecast_power, unavailable)
    for item in ({"task": "power", "days": days[:-1]}, {"task": "report", "query": "   "}):
        assert graph.invoke(item)["trace"] == ["unsupported"]
    assert not calls
    request = {"task": "report", "query": question, "result": {"old": True}}
    out = graph.invoke(request)
    assert calls == ["report"] and out["trace"] == ["report"]
    assert out["status"] == "failed" and out["error"] == "report_unavailable" and out["result"] == {}
    incomplete = dict(fake_report(question), status="insufficient_evidence")
    for response, error in [({}, "report_contract"), (incomplete, "insufficient_evidence")]:
        test_graph = build_graph(forecast_power, lambda query: response)
        assert test_graph.invoke(request)["error"] == error

    class WrongUnit:
        def invoke(self, args):
            return dict(forecast_power.invoke(args), unit="kWh")

    invalid = build_graph(WrongUnit(), fake_report).invoke({"task": "power", "days": days})
    assert invalid["status"] == "failed" and invalid["error"] == "power_contract"
    print("[모의] 입력 거부 2건 · 보고서 오류 3건 · 전력 단위 오류 1건 확인")


def main():
    args = options()
    days, power_tool, expected = prepare_power(args.live_power)
    question = "최근 회의 보고서의 핵심은 무엇인가요?"
    verify_failures(days, question)
    graph = build_graph(power_tool, select_report(args.live_report))
    power = graph.invoke({"task": "power", "days": days})
    assert power["trace"] == ["power"] and power["status"] == "ok"
    assert power["result"] == expected
    print("전력", power["trace"], power["result"], "· Tool 직접 호출과 일치")
    report = graph.invoke({"task": "report", "query": question})
    assert report["trace"] == ["report"]
    print("보고서", report["trace"], report["status"], report["error"])
    if report["status"] != "ok":
        raise CallFailure(report["error"])


if __name__ == "__main__":
    run(main)
