"""실행 모드에 따라 AgentService에 모의 함수나 HTTP 함수를 연결한다."""
from functools import partial

from app.agent import AgentService
from app.core.settings import Settings
from app.tools.power_tool import fake_power, power_http
from app.tools.report_tool import fake_report, report_http


class Runtime:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings.load()
        if self.settings.mode == "mock":
            self.agent = AgentService(fake_report, fake_power)
        else:
            # partial로 settings를 고정해 두면 노드는 질문 또는 days만 넘기면 된다.
            report = partial(report_http, settings=self.settings)
            power = partial(power_http, settings=self.settings)
            self.agent = AgentService(report, power)

    def health(self) -> dict:
        # 시연 API의 실행 모드만 반환한다. 전력 서버의 상태는 /ai-core/health에서 확인한다.
        return {"status": "ok", "mode": self.settings.mode}
