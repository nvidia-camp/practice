"""5교시 공용 실행기. 기본 실행은 외부로 요청을 보내지 않습니다."""
import argparse
import json
import os
from datetime import date, datetime, timedelta
from pathlib import Path

from .live import CallFailure, INPUT_HINTS, load_days, power_http, report_http


def sample_days():
    """테스트끼리 영향을 주지 않게 호출할 때마다 새 목록을 만듭니다."""
    start = date(2020, 1, 1)
    return [{"date": (start + timedelta(days=i)).isoformat(), "gwh": 1000.0}
            for i in range(28)]


def fake_power(days):
    """1234는 경로 비교를 위해 고정한 값입니다. 모델 추론에 사용하지 않습니다."""
    next_day = date.fromisoformat(days[-1]["date"]) + timedelta(days=1)
    return {"task": "power", "date": next_day.isoformat(), "unit": "GWh",
            "model": "fixture", "value": 1234.0}


def fake_report(query):
    return {"status": "completed", "answer": "[모의] 보고서 조회를 마쳤습니다.",
            "sources": [], "tool_trace": []}


def save_record(summary: dict) -> Path:
    """최신 실행 결과를 저장하고 실제 서버의 이전 응답은 history/에 보관합니다."""
    folder = Path(__file__).resolve().parents[1] / "outputs"
    name = f"{summary['mode']}_{summary['case']}"
    path = folder / f"{name}.json"
    try:
        folder.mkdir(exist_ok=True)
        if summary["mode"] != "mock":
            # 실제 서버 응답에는 기록 시각과 어느 단계에서 끝났는지도 남깁니다.
            # 이번 요청이 실패해도 기록을 갱신해야 직전 성공 결과와 혼동하지 않습니다.
            now = datetime.now().astimezone()
            summary["recorded_at"] = now.isoformat(timespec="seconds")
            if path.is_file():
                history = folder / "history"
                history.mkdir(exist_ok=True)
                path.rename(history / f"{name}_before_{now:%Y%m%d_%H%M%S_%f}.json")
        path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError:
        raise SystemExit("기록 저장 실패 · graph09/outputs 폴더의 쓰기 권한을 확인하고 이전 파일은 이번 결과에서 제외하세요.") from None
    return path.relative_to(folder.parent.parent)


def run_demo(build_graph):
    parser = argparse.ArgumentParser(description="5교시 · 통합 Graph의 실행 경로 확인")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live-power", action="store_true", help="실제 로컬 전력 예측")
    mode.add_argument("--live-report", action="store_true", help="승인된 보고서 Agent 한 번 호출")
    mode.add_argument("--case", choices=["power", "retry", "limit", "invalid", "unsupported",
                                       "help", "report", "report-fail"], default="power",
                      help="모의 실습 시나리오")
    args = parser.parse_args()
    case = "power" if args.live_power else "report" if args.live_report else args.case
    if args.live_report and (os.getenv("ALLOW_REPORT_LIVE") != "1" or not os.getenv("REPORT_BASE_URL")):
        raise SystemExit("실제 보고서 호출 차단 · 사전 승인과 환경 설정이 필요합니다.")
    # 이 실행기의 모의 장애는 매번 처음부터 재현됩니다.
    calls = {"power": 0, "report": 0}

    def power(days):
        calls["power"] += 1
        if case == "limit" or (case == "retry" and calls["power"] == 1):
            raise CallFailure("simulated_timeout", retryable=True)
        if args.live_power and calls["power"] > 2:
            raise CallFailure("power_limit_exceeded")
        return power_http(days) if args.live_power else fake_power(days)

    def report(query):
        calls["report"] += 1
        if args.live_report and calls["report"] > 1:
            raise CallFailure("report_already_called")
        if case == "report-fail":
            raise CallFailure("simulated_report_error", retryable=True)
        return report_http(query) if args.live_report else fake_report(query)

    # 실제 입력 파일은 Day08과 동일합니다. 모의 테스트는 날짜와 수치가 고정된 별도 자료입니다.
    source = "live-power" if args.live_power else "live-report" if args.live_report else "mock"
    task = {"retry": "power", "invalid": "power", "limit": "power",
            "unsupported": "weather", "report-fail": "report"}.get(case, case)
    payload = {"task": task, "trace": []}
    if task == "power":
        try:
            days = load_days() if args.live_power else sample_days()
        except CallFailure as exc:
            # 입력 파일 문제는 Graph가 시작되기 전이므로 방문한 Node도, 호출한 업무도 없습니다.
            record = save_record({
                "mode": source, "case": case, "phase": "input", "status": "failed",
                "attempts": 0, "trace": [], "calls": calls, "error": exc.code,
            })
            raise SystemExit(
                f"입력 준비 실패 · {exc.code} · {INPUT_HINTS[exc.code]}\n"
                f"Graph 미실행 · 업무 호출 0회 · 기록 {record}"
            ) from None
        # --case invalid는 모의 입력에서 1일을 빼고 prepare의 거부 경로를 관찰합니다.
        payload["days"] = days[:-1] if case == "invalid" else days
    if task == "report":
        payload["query"] = "최근 업무 보고서의 처리 현황을 알려 주세요."
    graph = build_graph(report, power)
    out = graph.invoke(payload, config={"recursion_limit": 20})
    # 실습용 trace에는 Node 이름만 저장합니다. 보고서 원문·질문·인증 정보는 파일에 남기지 않습니다.
    summary = {key: out[key] for key in ("status", "attempts", "trace", "error")}
    summary.update(mode=source, case=case, calls=calls)
    if task == "power" and out["status"] == "ok":
        summary["prediction"] = {k: out["result"][k] for k in ("date", "model", "value", "unit")}
    if source != "mock":
        summary["phase"] = "graph"
    path = save_record(summary)
    print(f"[{source}] {case}  |  {out['status']}  |  업무 시도 {out['attempts']}회")
    print(" → ".join(out["trace"]))
    print("업무별 호출 횟수", calls)
    if args.live_report:
        print("보고서 상태", out["result"].get("status", out["error"]))
    else:
        print(out["answer"])
    print("기록", path)
    if out["attempts"] != sum(calls.values()):
        raise SystemExit("시도 횟수와 실제 호출 횟수가 다릅니다.")
    if source != "mock" and out["status"] != "ok":
        raise SystemExit("실제 호출 실패 · " + out["error"])
    if source == "mock":
        expected = "failed" if case in {"invalid", "unsupported", "limit", "report-fail"} else "ok"
        assert out["status"] == expected, "예상 상태와 다릅니다. pytest로 세부 조건을 확인하세요."
