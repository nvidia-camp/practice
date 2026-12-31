"""Advanced 추가 검사. check.py가 요청한 한 교시만 불러옵니다.

모의 결과에서 필드 하나를 바꿨을 때 검증 함수가 그 차이를 잡아내는지 확인합니다.
"""
from importlib import import_module
from pathlib import Path
import sys
from unittest.mock import Mock, patch


def expect_rejection(call, note):
    # 잘못된 값이 들어왔을 때 assert가 실패해야 정상입니다.
    try:
        call()
    except AssertionError:
        return
    raise AssertionError(note)


def check_routing():
    sys.path.insert(0, str(Path(__file__).resolve().parent / "labs"))
    lesson = import_module("03_route_graph")
    # 제안 자체가 잘못된 경우와 허용된 이름이지만 질문과 맞지 않는 경우를 구분합니다.
    for raw, reason in [({"task": "power", "extra": 1}, "schema_error"),
                        ({"task": "report"}, "mismatch")]:
        graph = lesson.build_graph(lambda text, fixture=raw: fixture)
        out = graph.invoke({"query": "전력 예측", "task": "unsupported",
                            "trace": [], "answer": "", "reason": ""})
        assert (out["task"], out["reason"]) == ("unsupported", reason), (
            f"A-03-02~03 · 전력 예측에 {raw}를 제안하면 {reason}으로 거절해야 합니다."
        )
        assert out["trace"] == ["classify", "unsupported"], "A-03-06 · 거절 경로를 확인하세요."

    # 검증 함수에 올바른 결과와 단 한 필드만 다른 예시를 전달합니다.
    correct = {"task": "power", "reason": "accepted", "trace": ["classify", "power"],
               "answer": "모의 응답"}
    for key, wrong in [("task", "report"), ("reason", "mismatch"),
                       ("trace", ["classify", "report"]), ("answer", "   ")]:
        graph = Mock()
        graph.invoke.return_value = {**correct, key: wrong}
        expect_rejection(
            lambda: lesson.check(graph, "전력 예측", "power", "accepted"),
            f"분류 결과 검사 · {key}가 틀려도 검사에 통과했습니다. 해당 필드의 assert를 확인하세요.",
        )


def check_regression_test():
    root = Path(__file__).resolve().parent / "graph09"
    sys.path[:0] = [str(root / "tests"), str(root)]
    suite = import_module("test_graph09")
    original = suite.run
    # 실제 Graph를 모의 호출로 실행한 다음 반환 사본의 한 항목만 바꿉니다.
    # patch 블록을 벗어나면 원래 함수로 복구됩니다. 저장된 파일은 변경하지 않습니다.
    for key, wrong in [("status", "ok"), ("error", ""), ("attempts", 2),
                       ("trace", ["prepare", "power", "verify", "power", "verify", "finalize"])]:
        def substitute(*args, **kwargs):
            return {**original(*args, **kwargs), key: wrong}

        with patch.object(suite, "run", substitute):
            expect_rejection(
                lambda: suite.test_tc08_malformed_power_response({"unit": "kWh"}),
                f"TC-08 · {key}가 잘못되어도 테스트가 통과합니다. assert를 확인하세요.",
            )


    # 결과의 attempts가 1이어도 실제 호출이 두 번이면 검사가 실패해야 합니다.
    tracked = []

    def keep_provider(*args, **kwargs):
        provider = Mock(*args, **kwargs)
        tracked.append(provider)
        return provider

    def duplicate_count(*args, **kwargs):
        result = original(*args, **kwargs)
        tracked[-1].call_count = 2
        return result

    with patch.object(suite, "Mock", keep_provider), patch.object(suite, "run", duplicate_count):
        expect_rejection(
            lambda: suite.test_tc08_malformed_power_response({"unit": "kWh"}),
            "TC-08 · 실제 power.call_count를 점검하세요. attempts와 따로 확인해야 합니다.",
        )


if __name__ == "__main__":
    {3: check_routing, 5: check_regression_test}[int(sys.argv[1])]()
