"""입력 날짜와 전력·보고서 응답의 필수 필드를 검증한다."""
from datetime import date, timedelta
from math import isfinite


# 날짜 누락이나 중복은 행 수만 세면 놓치므로 이웃한 두 날짜의 차이도 확인한다.
def valid_days(days: list[dict]) -> bool:
    if not isinstance(days, list) or len(days) != 28:
        return False
    try:
        if any(not isinstance(p, dict) or set(p) != {"date", "gwh"} for p in days):
            return False
        dates = [date.fromisoformat(p["date"]) for p in days]
        if any(p["date"] != d.isoformat() for p, d in zip(days, dates)):
            return False
        if any(b - a != timedelta(days=1) for a, b in zip(dates, dates[1:])):
            return False
        if dates[-1] == date.max:
            return False
        return all(type(p["gwh"]) in (int, float)
                   and isfinite(p["gwh"]) and 0 < p["gwh"] <= 100000
                   for p in days)
    except (KeyError, ValueError, TypeError, OverflowError):
        return False


def finite_number(value) -> bool:
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False

def valid_power(result: dict, days: list[dict]) -> bool:
    expected = (date.fromisoformat(days[-1]["date"]) + timedelta(days=1)).isoformat()
    return (isinstance(result, dict)
            and result.get("task") == "power"
            and isinstance(result.get("model"), str) and bool(result["model"].strip())
            and result.get("date") == expected and result.get("unit") == "GWh"
            and finite_number(result.get("value")))


def valid_report(result: dict) -> bool:
    """여기서는 응답 형식만 검사한다. 완료 여부는 report 노드에서 completed와 비교한다."""
    return (isinstance(result, dict)
            and result.get("status") in ("completed", "insufficient_evidence", "incomplete")
            and isinstance(result.get("answer"), str) and bool(result["answer"].strip())
            and isinstance(result.get("sources"), list)
            and isinstance(result.get("tool_trace"), list))
