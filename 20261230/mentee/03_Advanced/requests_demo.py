# 7교시 · 실제 HTTP 요청과 입력 오류 응답 확인  |  수강생 · Advanced
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# 먼저 7교시까지의 과제를 저장하세요. 7교시 수정 파일은 model_slot.py · mcp_stdio.py · mcp_client.py입니다.
# 창 A · 서버를 이미 켰다면 창 B로 이동하세요. 코드를 고쳤다면 Ctrl+C로 종료한 후 다시 시작하세요.
# cd "/c/workspace/Day08/mentee/03_Advanced"
# python -m uvicorn existing_app:app --host 127.0.0.1 --port 8010
# 창 B · 창 A에 Application startup complete가 보이면 A는 켜 두고 새 Git Bash에서 실행하세요.
# cd "/c/workspace/Day08/mentee/03_Advanced"
# BASE=http://127.0.0.1:8010
# curl -fsS "$BASE/reports/63"
# curl -fsS "$BASE/ai-core/health"
# curl -fsS "$BASE/ai-core/model-info"
# health가 {"ready":true}이고 모델 정보가 보이면 같은 창 B에서 이어서 실행합니다.
# python requests_demo.py "$BASE"
# 정상 입력 3건은 200입니다. 마지막 27일 입력에서 422가 나오면 입력 검사가 정상입니다.
# 8010이 사용 중이면 A의 --port와 B의 BASE를 함께 변경하세요. 7교시를 마치면 창 A에서 Ctrl+C를 누르세요.

"""실제 HTTP 호출. 같은 폴더에서 별도 터미널로 서버를 실행하세요."""
import json
from pathlib import Path
import httpx
from ai_core import samples, ROOT, Core
from agent_tools import HttpModel


if __name__ == "__main__":
    import sys
    base = sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8010"
    from lab import require,save_result
    require(7)
    calls=[]
    local, remote = Core(), HttpModel(base)
    for req in samples():
        out = remote.invoke(req)
        print("HTTP 200",out)
        assert out == local.invoke(req), "서버와 로컬의 설정 및 가중치가 같은지 확인하세요."
        calls.append(out)
        if req.task != "image":
            save_result(req.task+"_request", req.model_dump(mode="json"))
    bad = samples()[-1].model_dump(mode="json")
    bad["days"].pop()
    resp = httpx.post(remote.url, json=bad, timeout=15, trust_env=False)
    print("27일 입력",resp.status_code)
    assert resp.status_code == 422

    save_result("http",dict(results=calls,invalid=422))
