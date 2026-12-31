"""5교시 Intermediate | 같은 Graph에서 전력 Tool과 보고서 Agent를 선택합니다. (교안 48~59쪽 · 1단계)

python 05_tool_graph.py                두 기능 모두 모의
python 05_tool_graph.py --live-power   전력만 Day08 Tool에 연결
python 05_tool_graph.py --live-report  승인된 환경에서 보고서 Agent를 한 번 호출
두 옵션을 함께 사용하면 두 기능 모두 실제 연결을 시도합니다.
"""
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from adapters.lesson5 import options, prepare_power, run, select_report
from adapters.live import CallFailure


class State(TypedDict, total=False):
    task: str
    days: list[dict]
    query: str
    result: dict
    trace: list[str]


def build_graph(power_tool, report_call):
    # 업무를 선택하는 함수와 실제로 일을 수행하는 Node를 분리합니다.
    def choose(state: State) -> str:
        # 허용된 이름만 반환하므로 예상치 못한 입력이 Graph 경로가 되지 않습니다.
        task = state.get("task", "")
        return task if task in ("power", "report") else "unsupported"

    def power(state: State) -> dict:
        # TODO 20261231-I-05-01 · LangChain Tool을 전력 Node에서 호출
        # state["days"]를 "days" 키 하나만 담은 딕셔너리로 만들어 power_tool.invoke에 넘기세요.
        # 도구 응답은 result에, ["power"]는 trace에 담아 딕셔너리로 반환합니다.
        # 실행 후 result가 도구를 직접 호출한 expected와 같은지 비교하세요.
        # BEGIN 20261231-I-05-01
        raise NotImplementedError("20261231-I-05-01")
        # END 20261231-I-05-01

    def report(state: State) -> dict:
        # TODO 20261231-I-05-02 · 보고서 Agent에 질문 전달
        # state["query"]에서 양끝 공백을 지운 문자열을 report_call에 넘기세요.
        # 응답을 result에, ["report"]를 trace에 넣어 딕셔너리로 반환합니다.
        # 한 요청에서 report_call은 한 번만 실행합니다. 오류가 나도 다시 부르지 않습니다.
        # BEGIN 20261231-I-05-02
        raise NotImplementedError("20261231-I-05-02")
        # END 20261231-I-05-02

    def checked_report(state: State) -> dict:
        # report의 반환값을 검사합니다. 검사 중에 보고서 함수를 다시 호출하지 않습니다.
        # status 값만으로는 본문 누락을 찾을 수 없으므로 응답 형식도 함께 검사합니다.
        update = report(state)
        result = update.get("result")
        if not (isinstance(result, dict)
                and result.get("status") in ("completed", "incomplete", "insufficient_evidence")
                and isinstance(result.get("answer"), str) and result["answer"].strip()
                and isinstance(result.get("sources"), list)
                and isinstance(result.get("tool_trace"), list)):
            raise CallFailure("report_contract")
        return update

    def unsupported(state: State) -> dict:
        return {"result": {"status": "failed"}, "trace": ["unsupported"]}

    builder = StateGraph(State)
    builder.add_node("power", power)
    # Graph에는 report라는 이름으로 등록합니다. 명령을 수행하고 검증까지 끝난 뒤에 State가 갱신됩니다.
    builder.add_node("report", checked_report)
    builder.add_node("unsupported", unsupported)
    # START에 조건을 걸면 입력의 task를 읽어 첫 업무를 바로 결정할 수 있습니다.
    # 고정 Edge까지 추가하면 함께 실행될 수 있으므로 분기점에는 조건 Edge만 둡니다.
    builder.add_conditional_edges(START, choose, {
        "power": "power", "report": "report", "unsupported": "unsupported"
    })
    for name in ("power", "report", "unsupported"):
        builder.add_edge(name, END)
    return builder.compile()


def main():
    args = options()
    days, power_tool, expected = prepare_power(args.live_power)
    graph = build_graph(power_tool, select_report(args.live_report))
    power = graph.invoke({"task": "power", "days": days})
    assert power["trace"] == ["power"] and power["result"] == expected
    print("전력", power["trace"], power["result"], "· Tool 직접 호출과 일치")

    other = graph.invoke({"task": "other"})
    assert other["trace"] == ["unsupported"]
    print("미지원", other["trace"])

    report = graph.invoke({"task": "report", "query": "  최근 회의 보고서의 핵심은 무엇인가요?  "})
    assert report["trace"] == ["report"]
    result = report["result"]
    # 전체 응답에는 문서 내용이 담길 수 있으므로 실행 경로 및 처리 상태만 기록합니다.
    print("보고서", report["trace"], result["status"], "· 완료 여부", result["status"] == "completed")
    # 응답 형식이 올바르더라도 근거가 부족하거나 작업이 끝나지 않으면 업무 성공으로 기록하지 않습니다.
    if result["status"] != "completed":
        raise CallFailure(result["status"])


if __name__ == "__main__":
    run(main)
