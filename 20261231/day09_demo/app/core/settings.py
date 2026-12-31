"""터미널 환경 변수와 day09_demo/.env에서 포트 및 서비스 주소를 읽는다."""
from dataclasses import dataclass, field
import os
from pathlib import Path
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    mode: str = "mock"
    port: int = 8020
    power_base_url: str = "http://127.0.0.1:8010"
    allow_report_live: bool = False
    report_base_url: str = ""
    report_lab_token: str = field(default="", repr=False)
    report_ca_file: str = ""

    @classmethod
    def load(cls, env_file: Path = ROOT / ".env"):
        # 환경 변수 > day09_demo/.env > 기본값
        local = dotenv_values(env_file, encoding="utf-8-sig", interpolate=False)

        def get(key: str, default: str = "") -> str:
            return (os.environ.get(key, local.get(key)) or "").strip() or default

        mode = get("DEMO_MODE", "mock").lower()
        if mode not in {"mock", "live"}:
            raise ValueError("DEMO_MODE에는 mock 또는 live를 입력하세요.")
        port = get("DEMO_PORT", "8020")
        if not port.isdecimal() or len(port) > 5 or not 1 <= int(port) <= 65535:
            raise ValueError("DEMO_PORT에는 1~65535 범위의 포트 번호를 입력하세요.")
        return cls(mode=mode, port=int(port),
                   power_base_url=get("POWER_BASE_URL", cls.power_base_url).rstrip("/"),
                   allow_report_live=get("ALLOW_REPORT_LIVE") == "1",
                   report_base_url=get("REPORT_BASE_URL").rstrip("/"),
                   report_lab_token=get("REPORT_LAB_TOKEN"),
                   report_ca_file=get("REPORT_CA_FILE"))
