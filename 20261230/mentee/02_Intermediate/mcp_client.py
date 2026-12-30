# 7교시 · 로컬 MCP 서버를 시작하고 요청 전송  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 먼저 7교시까지의 과제를 저장하세요. 7교시 수정 파일은 model_slot.py · agent_tools.py입니다.
# Git Bash 한 창에서 다음 명령만 실행하세요. HTTP 서버는 필요하지 않습니다.
# python agent_demo.py --via mcp
# agent_demo.py가 mcp_client.py를 통해 mcp_stdio.py를 자동으로 시작하고 종료합니다.
# mcp_stdio.py만 실행하면 입력을 기다립니다. 그때는 Ctrl+C로 종료한 뒤 위 명령을 쓰세요.
# 응답은 outputs/agent_mcp.json에서 확인합니다.

"""같은 로컬 MCP 서버를 여러 호출자가 공유할 수 있도록 세션을 열고 닫습니다."""
import json,queue,subprocess,sys,threading
from pathlib import Path
from contextlib import contextmanager

TOOL={"table":"classify_table","image":"classify_photo","power":"forecast_power"}

class Client:
    def __init__(self,process):
        self.proc=process
        self.lines=queue.Queue()
        self.rid=0
        def reader():
            for line in process.stdout:
                self.lines.put(line)
            self.lines.put(None)
        threading.Thread(target=reader,daemon=True).start()

    def send(self,method,params,notice=False):
        msg={"jsonrpc":"2.0","method":method,"params":params}
        if not notice:
            self.rid+=1
            msg["id"]=self.rid
        self.proc.stdin.write(json.dumps(msg)+"\n")
        self.proc.stdin.flush()
        if notice:
            return
        try:
            line=self.lines.get(timeout=60)
        except queue.Empty:
            raise RuntimeError("MCP 응답 시간 초과. 서버의 표준 오류와 가중치 경로를 확인하세요.")
        if not line:
            raise RuntimeError("MCP 서버가 종료되었습니다. 위의 파이썬 오류를 확인하세요.")
        response=json.loads(line)
        if response.get("id")!=self.rid or "error" in response:
            raise ValueError(response.get("error","요청 ID 불일치"))
        return response["result"]

    def start(self):
        hello=self.send("initialize",dict(protocolVersion="2025-06-18",capabilities={},
                        clientInfo=dict(name="day08",version="1.0")))
        if hello["protocolVersion"]!="2025-06-18" or "tools" not in hello["capabilities"]:
            raise ValueError("지원하는 도구와 버전을 확인하세요.")
        self.send("notifications/initialized",{},notice=True)
        self.tools={t["name"]:t for t in self.send("tools/list",{})["tools"]}
        if not set(TOOL.values()).issubset(self.tools):
            raise ValueError("수업용 도구 3개가 필요합니다.")
        print("MCP initialize → initialized → tools/list",list(self.tools))

    def invoke(self,req):
        name=TOOL[req.task]
        args=req.model_dump(mode="json",exclude={"task"})
        result = self.send("tools/call", {"name":name,"arguments":args})
        if result["isError"]:
            raise ValueError(result["content"][0]["text"])
        return json.loads(result["content"][0]["text"])

@contextmanager
def session():
    script=Path(__file__).with_name("mcp_stdio.py")
    proc=subprocess.Popen([sys.executable,str(script)],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True,encoding="utf-8")
    try:
        client=Client(proc)
        client.start()
        yield client
    finally:
        proc.stdin.close()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait()
