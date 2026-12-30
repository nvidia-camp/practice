# 7교시 · 직접 호출·LangChain 도구·MCP·HTTP 결과 대조  |  수강생 · Advanced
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
# python agent_tools.py --http --base "$BASE"
# python agent_demo.py --via all --with-http --base "$BASE"
# python test_work.py 7
# 4개 경로의 결과는 outputs/agent_all.json에 저장됩니다. HTTP를 포함하려면 --with-http가 필요합니다.
# 8010이 사용 중이면 A의 --port와 B의 BASE를 함께 변경하세요. 7교시를 마치면 창 A에서 Ctrl+C를 누르세요.

"""경로와 업무를 분리한 규칙 기반 수업용 Agent입니다. 외부 LLM 키가 필요 없습니다."""
import argparse
import torch
from ai_core import samples, Core
from model_slot import forecast
from agent_tools import HttpModel,make_tools
from mcp_client import TOOL,session
from lab import require,save_result

class ToolAdapter:
    def __init__(self,provider):
        self.by_name={t.name:t for t in make_tools(provider)}

    def invoke(self,req):
        args=req.model_dump(mode="json",exclude={"task"})
        return self.by_name[TOOL[req.task]].invoke(args)

class ReportAgent:
    def __init__(self,provider):
        self.provider=provider

    def run(self,req):
        # 업무 유형은 사용자가 선택합니다. 언어 모델이 도구를 자동 선택하는 단계는 후속 수업입니다.
        if req.task=="power":
            return forecast(self.provider,req)
        return self.provider.invoke(req)

class ReviewAgent:
    def __init__(self,provider):
        self.provider=provider

    def review(self,req,original):
        # 동일한 모델과 입력을 다른 호출자가 다시 요청합니다. 출력 일치와 예측 정확도는 별개입니다.
        replay=self.provider.invoke(req)
        if replay!=original:
            raise AssertionError(f"{req.task} 응답 불일치")
        return replay

def demo(provider,data):
    author,reviewer=ReportAgent(provider),ReviewAgent(provider)
    rows=[]
    for req in data:
        result=author.run(req)
        reviewer.review(req,result)
        print("보고 → 재검사",result)
        rows.append(result)
    return rows

if __name__=="__main__":
    require(7)
    torch.set_num_threads(2)
    p=argparse.ArgumentParser()
    p.add_argument("--via",choices=["direct","tool","mcp","http","all"],default="all")
    p.add_argument("--base",default="http://127.0.0.1:8010")
    p.add_argument("--with-http",action="store_true",help="실행 중인 서버를 포함해 네 경로 대조")
    args=p.parse_args()
    data=samples()
    results={}
    if args.via in ("direct","all"):
        results["direct"]=demo(Core(),data)
    if args.via in ("tool","all"):
        results["tool"]=demo(ToolAdapter(Core()),data)
    if args.via in ("mcp","all"):
        with session() as shared:
            results["mcp"]=demo(shared,data)
    if args.via=="http" or (args.via=="all" and args.with_http):
        results["http"]=demo(HttpModel(args.base),data)
    first=next(iter(results.values()))
    if not all(x==first for x in results.values()):
        raise AssertionError("경로별로 동일한 모델·가중치·입력이 사용됐는지 점검하세요.")
    save_result("agent_"+args.via,results)
    print("두 호출자의 응답 확인 완료",list(results))
