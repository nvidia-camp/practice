"""동봉된 28일치 JSON을 실제 전력 서버에 보내고 예측값과 그래프 경로를 출력한다."""
from dataclasses import replace
import json

from app.core.runtime import Runtime
from app.core.settings import ROOT, Settings
from app.schemas.agent import AskRequest
from app.services.validator import valid_days


def main():
    # 이 명령은 DEMO_MODE 설정과 무관하게 전력 서버를 호출한다.
    path = ROOT / "data" / "power_request.json"
    try:
        req = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, RecursionError):
        raise SystemExit("data/power_request.json과 UTF-8 JSON 형식을 확인하세요.") from None
    if (not isinstance(req, dict) or set(req) != {"task", "days"}
            or req["task"] != "power" or not valid_days(req["days"])):
        raise SystemExit("power 업무와 연속된 28일 입력을 확인하세요.")
    runtime = Runtime(replace(Settings.load(), mode="live", allow_report_live=False))
    out = runtime.agent.ask(AskRequest(**req))
    print(out.status, out.answer, out.trace)
    if out.status != "ok":
        raise SystemExit("전력 서비스와 POWER_BASE_URL을 확인하세요.")


if __name__ == "__main__":
    main()
