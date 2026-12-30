# 7교시 · 표준 입출력으로 MCP 요청에 응답  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 먼저 7교시까지의 과제를 저장하세요. 7교시 수정 파일은 model_slot.py · agent_tools.py입니다.
# Git Bash 한 창에서 다음 명령만 실행하세요. HTTP 서버는 필요하지 않습니다.
# python agent_demo.py --via mcp
# agent_demo.py가 mcp_client.py를 통해 mcp_stdio.py를 자동으로 시작하고 종료합니다.
# mcp_stdio.py만 실행하면 입력을 기다립니다. 그때는 Ctrl+C로 종료한 뒤 위 명령을 쓰세요.
# 응답은 outputs/agent_mcp.json에서 확인합니다.

"""교육용 MCP 2025-06-18 stdio 서버. 로컬 프로세스의 표준 입출력으로만 통신합니다."""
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
        schema["properties"].pop("task")
        schema["required"].remove("task")
        tools.append(dict(name=name, description=desc, inputSchema=schema))
    return tools


def call(core, params):
    name = params["name"]
    cls, task, _ = SPECS[name]
    try:
        req = cls(task=task, **params.get("arguments", {}))
        result = core.invoke(req)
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
