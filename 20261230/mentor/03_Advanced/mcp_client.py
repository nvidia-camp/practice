# 7교시 · 로컬 MCP 서버를 시작하고 요청 전송  |  강사 · Advanced
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentor/03_Advanced"
# 7교시 시연 전 model_slot.py · mcp_stdio.py · mcp_client.py에서 해당 교시 해설과 구현을 확인하세요.
# Git Bash 한 창에서 다음 명령만 실행하세요. HTTP 서버는 필요하지 않습니다.
# python agent_demo.py --via mcp
# agent_demo.py가 mcp_client.py를 통해 mcp_stdio.py를 자동으로 시작하고 종료합니다.
# mcp_stdio.py만 실행하면 입력을 기다립니다. 그때는 Ctrl+C로 종료한 뒤 위 명령을 쓰세요.
# 응답은 outputs/agent_mcp.json에서 확인합니다.

"""같은 로컬 MCP 서버를 여러 호출자가 공유할 수 있도록 세션을 열고 닫습니다."""
from lab import Need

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
        # 해설 20261230-A-07-04 · 초기화 완료 알림 보내기 [필수]
        # initialize 응답 검증이 끝났습니다. notifications/initialized에 빈 매개변수 사전을 실어 self.send로 보내세요.
        # 알림 모드를 켜서 ID를 붙이지 않고 응답을 기다리지 않게 하세요. 다음 tools/list가 성공해야 합니다.
        # 초기화 요청은 응답을 기다리지만 완료 알림은 기다리지 않습니다. 이 서버는 완료 알림을 확인한 뒤 도구 호출을 받습니다.
        # BEGIN 20261230-A-07-04
        self.send("notifications/initialized",{},notice=True)
        # END 20261230-A-07-04
        self.tools={t["name"]:t for t in self.send("tools/list",{})["tools"]}
        if not set(TOOL.values()).issubset(self.tools):
            raise ValueError("수업용 도구 3개가 필요합니다.")
        print("MCP initialize → initialized → tools/list",list(self.tools))

    def invoke(self,req):
        name=TOOL[req.task]
        args=req.model_dump(mode="json",exclude={"task"})
        # 해설 20261230-A-07-05 · 선택한 MCP 도구 호출하기 [필수]
        # name과 args가 준비되었습니다. tools/call 요청의 매개변수에 name과 arguments를 채워 self.send에 전달하세요.
        # 결과 객체를 result에 담습니다. 아래에서 isError를 확인한 뒤 content의 텍스트를 읽습니다.
        # 목록의 순서를 믿지 않고 업무에 대응하는 도구 이름을 사용합니다. 요청 ID를 대조하는 단계는 send가 맡고 도구 실행 오류는 여기서 구분합니다.
        # BEGIN 20261230-A-07-05
        result = self.send("tools/call", {"name":name,"arguments":args})
        # END 20261230-A-07-05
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
