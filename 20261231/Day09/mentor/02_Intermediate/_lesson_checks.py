"""Intermediate 5교시 보조 검사. check.py가 모의 보고서 호출만 실행합니다.

보고서 함수에 전달한 질문과 실제 호출 횟수를 비교합니다.
"""
from importlib import import_module
from unittest.mock import Mock

from adapters.live import CallFailure


def check_report_call():
    lesson = import_module("05_tool_graph")
    for fail in (False, True):
        # 모의 함수는 실제 보고서 서비스와 같은 구조로 답하거나 일시 오류를 냅니다.
        power_tool = Mock()
        report = Mock(return_value={"status": "completed", "answer": "모의 응답",
                                    "sources": [], "tool_trace": []})
        if fail:
            report.side_effect = CallFailure("mock_unavailable", retryable=True)
        graph = lesson.build_graph(power_tool, report)
        try:
            out = graph.invoke({"task": "report", "query": "  보고서 조회 요청  "})
        except CallFailure:
            if not fail:
                raise
        else:
            assert out["trace"] == ["report"], "보고서 분기 · 보고서 경로만 실행해야 합니다."
        # 일시 오류가 나더라도 바깥 Graph가 보고서 Agent를 다시 호출하지 않습니다.
        assert report.call_count == 1, (
            f"I-05-02 · 문자열 한 개를 한 번만 보내세요. 현재 호출 {report.call_count}회"
        )
        report.assert_called_once_with("보고서 조회 요청")
        power_tool.invoke.assert_not_called()

    # HTTP 응답의 status 한 항목만으로 완료를 판단할 수는 없습니다.
    partial = Mock(return_value={"status": "completed"})
    graph = lesson.build_graph(Mock(), partial)
    try:
        graph.invoke({"task": "report", "query": "보고서 조회 요청"})
    except CallFailure as exc:
        assert exc.code == "report_contract", "응답 항목이 빠졌을 때 오류 코드 확인"
    else:
        raise AssertionError("5교시 · 불완전한 보고서 응답을 완료로 처리했습니다.")
    partial.assert_called_once_with("보고서 조회 요청")


if __name__ == "__main__":
    check_report_call()
