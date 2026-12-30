# 7교시 · 표준 입출력으로 MCP 요청에 응답  |  강사 · Advanced
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentor/03_Advanced"
# 7교시 시연 전 model_slot.py · mcp_stdio.py · mcp_client.py에서 해당 교시 해설과 구현을 확인하세요.
# Git Bash 한 창에서 다음 명령만 실행하세요. HTTP 서버는 필요하지 않습니다.
# python agent_demo.py --via mcp
# agent_demo.py가 mcp_client.py를 통해 mcp_stdio.py를 자동으로 시작하고 종료합니다.
# mcp_stdio.py만 실행하면 입력을 기다립니다. 그때는 Ctrl+C로 종료한 뒤 위 명령을 쓰세요.
# 응답은 outputs/agent_mcp.json에서 확인합니다.

"""교육용 MCP 2025-06-18 stdio 서버. 로컬 프로세스의 표준 입출력으로만 통신합니다."""
from lab import Need

import json, sys
from ai_core import Core, Table, Picture, Power
from pydantic import ValidationError

SPECS = {
    "classify_table": (Table, "table", "측정값 한 행을 분류합니다."),
    "classify_photo": (Picture, "image", "동물 사진 한 장을 분류합니다."),
    "forecast_power": (Power, "power", "과거 28일로 다음 날 소비량을 GWh로 예측합니다.")
}


def catalog():
    tools = []
    for name, (cls, task, desc) in SPECS.items():
        schema = cls.model_json_schema()
        # 해설 20261230-A-07-02 · 도구 입력 스키마를 업무별로 정리하기 [필수]
        # schema는 요청 모델에서 생성한 JSON Schema입니다. 도구 이름으로 결정되는 task를 properties와 required 두 곳에서 제거하세요.
        # 목록 조회 시 표는 values, 사진은 image_b64, 전력은 days만 필수로 남아야 합니다.
        # 서버가 업무 구분자를 채웁니다. properties만 지우고 required에 남기면 호출자가 채울 수 없는 필드를 요구하게 됩니다.
        # BEGIN 20261230-A-07-02
        schema["properties"].pop("task")
        schema["required"].remove("task")
        # END 20261230-A-07-02
        tools.append(dict(name=name, description=desc, inputSchema=schema))
    return tools


def call(core, params):
    name = params["name"]
    cls, task, _ = SPECS[name]
    try:
        # 해설 20261230-A-07-03 · MCP 요청을 AI Core로 연결하기 [필수]
        # 도구 이름에 맞는 요청 클래스 cls와 업무명 task가 이미 정해졌습니다. params에서 arguments 사전을 꺼내 요청 객체 req를 생성하세요.
        # 공통 추론기로 실행해 result에 저장합니다. 잘못된 날짜는 아래 예외 처리로 전달하세요.
        # 클라이언트가 보낸 인자를 해당 업무의 Pydantic 모델에 넣어 검증합니다. FastAPI와 같은 Core를 써야 전처리 규칙이 갈라지지 않습니다.
        # BEGIN 20261230-A-07-03
        req = cls(task=task, **params.get("arguments", {}))
        result = core.invoke(req)
        # END 20261230-A-07-03
        text = json.dumps(result, ensure_ascii=False)
        return {"content":[{"type":"text","text":text}], "isError":False}
    except (ValidationError, ValueError, TypeError):
        return {"content":[{"type":"text","text":"입력 이름, 길이, 순서와 단위를 확인하세요."}], "isError":True}


def serve():
    from lab import require
    require(7)
    core = Core()
    initialized = False
    for line in sys.stdin:
        reply = {"jsonrpc":"2.0", "id":None}
        try:
            msg = json.loads(line)
            method = msg["method"]
            if "id" not in msg:
                if method == "notifications/initialized":
                    initialized = True
                continue
            reply["id"] = msg["id"]
            if method == "initialize":
                reply["result"] = dict(protocolVersion="2025-06-18", capabilities={"tools":{}},
                                       serverInfo={"name":"day08-local","version":"1.0.0"})
            elif method == "ping":
                reply["result"] = {}
            elif not initialized:
                reply["error"] = {"code":-32600,"message":"Initialize first"}
            elif method == "tools/list":
                reply["result"] = {"tools":catalog()}
            elif method == "tools/call":
                reply["result"] = call(core,msg["params"])
            else:
                reply["error"] = {"code":-32601,"message":"Method not found"}
        except (KeyError, TypeError, ValueError):
            reply["error"] = {"code":-32602,"message":"Check parameters"}
        print(json.dumps(reply,ensure_ascii=True),flush=True)


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    serve()
