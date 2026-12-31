"""5교시 도구 호출. 모의 함수와 실제 서버에 같은 형식으로 입력을 전달합니다."""
import argparse
from datetime import date, timedelta
import math
import os
from pathlib import Path
import sys

import httpx
from langchain_core.tools import tool

from .live import (CallFailure, INPUT_HINTS, load_days, power_base, power_http,
                   power_request, report_http, valid_days)


@tool
def forecast_power(days: list[dict]) -> dict:
    """실습용 고정 수치를 반환합니다. 실제 전력 예측을 수행하지 않습니다."""
    if not valid_days(days):
        raise CallFailure("power_input")
    tomorrow = date.fromisoformat(days[-1]["date"]) + timedelta(days=1)
    return {"task": "power", "date": tomorrow.isoformat(), "unit": "GWh",
            "model": "fixture", "value": 1234.0}


def fake_report(question: str) -> dict:
    # 기본 실습에서는 실제 Agent 대신 미리 정한 응답을 반환합니다.
    return {"status": "completed", "answer": "[모의] 보고서 조회 완료",
            "sources": [], "tool_trace": []}


def real_power_tool():
    """--live-power 옵션을 주면 DAY08_DIR에서 agent_tools.py를 읽습니다."""
    folder = os.getenv("DAY08_DIR")
    if not folder or not (Path(folder) / "agent_tools.py").is_file():
        raise CallFailure("DAY08_DIR에 Day08의 agent_tools.py가 있는 난이도 폴더를 지정하세요.")
    # 기존 모듈은 같은 폴더의 ai_core, sequence 등을 가져오므로 폴더 경로가 필요합니다.
    # 분리한 HTTP 클라이언트만 사용합니다. 로컬에서 Core()를 또 만들지 않습니다.
    sys.path.insert(0, str(Path(folder).resolve()))
    try:
        from agent_tools import HttpModel, make_tools
        tools = {t.name: t for t in make_tools(HttpModel(power_base()))}
        return tools["forecast_power"]
    except (ImportError, OSError, KeyError, RuntimeError) as exc:
        raise CallFailure(f"Day08 환경과 완성된 Tool을 확인하세요. 원인 유형 {type(exc).__name__}") from None
    finally:
        sys.path.pop(0)


def options(include_report: bool = True):
    parser = argparse.ArgumentParser(description="5교시 · 기존 Tool을 Graph에서 사용합니다.")
    parser.add_argument("--live-power", action="store_true", help="Day08 API 및 전력 Tool 연결")
    if include_report:
        parser.add_argument("--live-report", action="store_true",
                            help="승인된 보고서 Agent 1회 호출. 유료 LLM 사용 가능")
    return parser.parse_args()


def valid_prediction(result, days) -> bool:
    expected = (date.fromisoformat(days[-1]["date"]) + timedelta(days=1)).isoformat()
    if not isinstance(result, dict):
        return False
    value = result.get("value")
    try:
        return (result.get("task") == "power" and result.get("date") == expected
                and result.get("unit") == "GWh"
                and isinstance(result.get("model"), str) and bool(result["model"].strip())
                and type(value) in (int, float) and math.isfinite(value))
    except OverflowError:
        return False


def prepare_power(live: bool):
    """직접 호출 결과를 기준으로 삼고, 같은 입력을 Node에서 다시 실행해 비교합니다."""
    # 도구 예제는 파일의 28일치를 씁니다. 통합 예제의 모의 입력은 sample_days()로 만듭니다.
    days = load_days()
    if live:
        power_tool = real_power_tool()
        health = power_request("health")
        info = power_request("model-info")
        meta = info.get("power") if isinstance(info, dict) else None
        if not isinstance(health, dict) or health.get("ready") is not True:
            raise CallFailure("power_not_ready")
        if (not isinstance(meta, dict) or meta.get("window") != 28
                or meta.get("horizon") != 1 or meta.get("unit") != "GWh"):
            raise CallFailure("power_model_info")
        print("[실제] health 통과 · model-info", meta)
        direct = power_http(days)
        if not valid_prediction(direct, days) or direct["model"] != meta.get("model"):
            raise CallFailure("power_contract")
        print("[실제] API 직접 예측", direct)
    else:
        power_tool = forecast_power
        print("[모의] 실제 API 호출 없음 · 고정 응답으로 실행 경로 확인")
    # invoke에는 Tool이 요구하는 days만 넣습니다. task는 Day08 Tool이 지정합니다.
    expected = power_tool.invoke({"days": days})
    if not valid_prediction(expected, days) or (live and direct != expected):
        raise CallFailure("power_tool_mismatch")
    print("Tool 직접 호출", power_tool.name, expected)
    return days, power_tool, expected


def select_report(live: bool):
    if not live:
        print("[모의] 보고서 응답")
        return fake_report
    print("[실제 요청 예정] 승인 설정 확인 후 1회 호출")
    used = False

    def once(question):
        # 실습 중 Edge를 잘못 연결해도 같은 Graph에서 두 번째 유료 요청을 보내지 않습니다.
        nonlocal used
        if used:
            raise CallFailure("report_call_limit")
        used = True
        return report_http(question)

    return once


def run(main):
    """실제 연동 실패를 모의 성공으로 바꾸지 않고 0이 아닌 종료 코드를 돌려줍니다."""
    try:
        main()
    except CallFailure as exc:
        if exc.code in INPUT_HINTS:
            raise SystemExit(f"입력 준비 실패 · {exc.code} · {INPUT_HINTS[exc.code]}") from None
        raise SystemExit(f"연동 확인 실패 · {exc.code}") from None
    except (httpx.HTTPError, httpx.InvalidURL, ValueError) as exc:
        raise SystemExit(f"데이터·서버·Day08 Tool 설정을 확인하세요. 원인 유형 {type(exc).__name__}") from None
