# 7교시 · LangChain 도구에서 예측 호출  |  강사 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# 7교시 시연 전 model_slot.py · agent_tools.py에서 해당 교시 해설과 구현을 확인하세요.
# 창 A · 서버를 이미 켰다면 창 B로 이동하세요. 코드를 고쳤다면 Ctrl+C로 종료한 후 다시 시작하세요.
# cd "/c/workspace/Day08/mentor/02_Intermediate"
# python -m uvicorn existing_app:app --host 127.0.0.1 --port 8010
# 창 B · 창 A에 Application startup complete가 보이면 A는 켜 두고 새 Git Bash에서 실행하세요.
# cd "/c/workspace/Day08/mentor/02_Intermediate"
# BASE=http://127.0.0.1:8010
# curl -fsS "$BASE/reports/63"
# curl -fsS "$BASE/ai-core/health"
# curl -fsS "$BASE/ai-core/model-info"
# health가 {"ready":true}이고 모델 정보가 보이면 같은 창 B에서 이어서 실행합니다.
# python agent_tools.py --http --base "$BASE"
# 선택 · 서버 없이 로컬 도구만 확인하려면 같은 폴더에서 이 명령만 실행합니다.
# python agent_tools.py
# 8010이 사용 중이면 A의 --port와 B의 BASE를 함께 변경하세요. 7교시를 마치면 창 A에서 Ctrl+C를 누르세요.

"""같은 업무를 맡는 로컬 호출과 HTTP 호출을 교체하고 LangChain Tool로 연결합니다."""
from lab import Need

import json
import httpx
from ai_core import Core, Table, Picture, Power, samples


class HttpModel:
    def __init__(self, base="http://127.0.0.1:8010"):
        self.url = base.rstrip("/") + "/ai-core/predict"

    def invoke(self, req):
        # 해설 20261230-I-07-02 · 추론 요청을 HTTP로 보내기 [필수]
        # req 안에는 날짜 객체도 있습니다. JSON 모드로 자료형을 바꿔 self.url에 POST하고 응답 객체를 r에 저장하세요.
        # httpx의 json 인자, 15초 제한, 환경 프록시 미사용 옵션을 지정합니다. 아래에서 상태와 본문을 읽습니다.
        # model_dump의 JSON 모드는 날짜를 문자열로 변환합니다. httpx의 json에는 직렬화한 문자열 대신 사전을 전달해야 중복 인코딩을 막습니다.
        # BEGIN 20261230-I-07-02
        r = httpx.post(self.url, json=req.model_dump(mode="json"), timeout=15, trust_env=False)
        # END 20261230-I-07-02
        r.raise_for_status()
        return r.json()


def make_tools(provider):
    from langchain_core.tools import tool

    @tool
    def classify_table(values: dict[str,float]) -> dict:
        """저장된 열 이름과 원 측정값으로 표 한 행을 분류합니다."""
        return provider.invoke(Table(task="table", values=values))

    @tool
    def classify_photo(image_b64: str) -> dict:
        """JPEG 또는 PNG 사진 한 장의 Base64로 동물 종류를 분류합니다."""
        return provider.invoke(Picture(task="image", image_b64=image_b64))

    @tool
    def forecast_power(days: list[dict]) -> dict:
        """연속 28일의 date와 gwh 목록으로 다음 날 전력 소비량을 예측합니다."""
        # 해설 20261230-I-07-03 · 도구의 인자를 예측 요청으로 변환하기 [필수]
        # forecast_power가 받은 days는 날짜와 소비량을 담은 사전 목록입니다. 업무 이름 power를 명시한 Power 객체로 검증하세요.
        # provider의 invoke에 요청을 넘기고 응답을 그대로 반환합니다. 호출자에게 파일 경로를 받지 마세요.
        # 업무 이름은 도구를 선택할 때 정해집니다. Power가 28일 연속성을 확인하고 provider에 따라 로컬 또는 HTTP로 전달합니다.
        # BEGIN 20261230-I-07-03
        return provider.invoke(Power(task="power", days=days))
        # END 20261230-I-07-03

    return [classify_table, classify_photo, forecast_power]


def run(provider):
    # Tool 선택 결과를 고정해 유료 LLM 없이 전송 경로만 재현합니다.
    tools = make_tools(provider)
    results = []
    for t, req in zip(tools, samples()):
        args = req.model_dump(mode="json", exclude={"task"})
        # 해설 20261230-I-07-04 · LangChain 도구 실제 실행하기 [필수]
        # t는 선택된 도구 객체이고 args에는 task를 제외한 인자만 들어 있습니다. 도구의 공개 실행 메서드에 사전을 전달하세요.
        # 반환 사전을 result에 담고 세 도구 각각의 이름과 실제 응답을 확인하세요.
        # 도구의 invoke는 입력 스키마를 확인한 뒤 함수를 실행합니다. 여기서 선택 순서는 고정되어 있으므로 LLM 계정 없이 전달 과정을 재현할 수 있습니다.
        # BEGIN 20261230-I-07-04
        result = t.invoke(args)
        # END 20261230-I-07-04
        print(t.name, result)
        results.append(result)
    return results


if __name__ == "__main__":
    import sys
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--http",action="store_true")
    p.add_argument("--base",default="http://127.0.0.1:8010")
    opts=p.parse_args()
    run(HttpModel(opts.base) if opts.http else Core())
