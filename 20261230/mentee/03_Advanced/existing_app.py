# 7교시 · 보고서와 AI Core를 한 서버에서 실행  |  수강생 · Advanced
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
# 서버가 시작되어도 health가 503이면 창 A의 오류와 7교시 과제, 모델 경로를 확인하세요.
# 8010이 사용 중이면 A의 --port와 B의 BASE를 함께 변경하세요. 7교시를 마치면 창 A에서 Ctrl+C를 누르세요.

"""수업용 기존 서비스의 사본입니다. 실제 업무 프로젝트를 수정할 필요가 없습니다."""
from fastapi import FastAPI
from service import router

app=FastAPI(title="기존 보고서 서비스 + AI Core")

@app.get("/reports/{report_id}")
def get_report(report_id:int):
    return {"id":report_id,"title":"전력 수요 보고서"}

# 기존 app을 다시 만들지 않고 도메인 라우터를 한 번만 등록합니다.
app.include_router(router)
