# 7교시 · 기존 Agent의 예측 함수 연결 확인  |  강사 · Advanced
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentor/03_Advanced"
# 7교시 시연 전 model_slot.py · mcp_stdio.py · mcp_client.py에서 해당 교시 해설과 구현을 확인하세요.
# python lab.py
# python model_slot.py
# 로컬에서 예측 연결을 확인한 뒤 existing_app.py 상단의 창 A와 창 B 순서로 HTTP를 검사하세요.

"""기존 Agent의 예측 전용 호출 지점에 꽂는 어댑터. 외부 요청은 기본적으로 없습니다."""
from lab import Need

import json
from datetime import date, timedelta
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from ai_core import Core, Power, samples


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task: Literal["power"]
    model: str
    date: date
    value: float = Field(allow_inf_nan=False)
    unit: Literal["GWh"]


class ChatForecast:
    def __init__(self, chat):
        self.chat = chat

    def invoke(self, req: Power):
        # 기존 채팅 모델 객체를 주입할 때만 호출됩니다. 외부 전송이 가능한 자료만 사용합니다.
        prompt = ("Predict the next day from the 28 daily totals. Reply only as JSON with "
                  "task=power, model=chat, date=YYYY-MM-DD, value=number, unit=GWh. "
                  + req.model_dump_json())
        return json.loads(self.chat.invoke(prompt).content)


def forecast(provider, req: Power):
    # Agent의 예측 함수는 provider 내부 구현을 알 필요가 없습니다.
    # 해설 20261230-A-07-01 · 예측 전용 호출부 교체하기 [필수]
    # provider에는 고정 응답을 주는 ChatForecast 또는 실제 AI Core가 전달됩니다. req로 공통 invoke를 호출하세요.
    # 반환 사전을 Pydantic의 Answer로 검증해 객체 answer에 담으세요. 모델명을 직접 적지 마세요.
    # 예측과 문장 생성을 분리하면 동일한 함수가 여러 예측 공급자를 사용할 수 있습니다. model_validate가 task, date, value, unit을 확인합니다.
    # 날짜가 입력 다음 날인지까지 보장하지는 않으므로 다음 조건문에서 따로 검사합니다.
    # BEGIN 20261230-A-07-01
    answer = Answer.model_validate(provider.invoke(req))
    # END 20261230-A-07-01
    if answer.date != req.days[-1].date + timedelta(days=1):
        raise ValueError("다음 날짜를 예측하지 않았습니다.")
    return answer.model_dump(mode="json")


if __name__ == "__main__":
    from lab import require
    require(7)
    from types import SimpleNamespace
    from unittest.mock import Mock
    req = samples()[2]
    fake = Mock()
    fake.invoke.return_value = SimpleNamespace(content=json.dumps(
        dict(task="power", model="chat_stub", date="2015-01-01", value=1200, unit="GWh")))
    print("계약 점검용 고정 응답", forecast(ChatForecast(fake), req))
    print("실제 모델", forecast(Core(), req))
