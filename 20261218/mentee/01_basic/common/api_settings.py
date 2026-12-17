"""선택 API만 참조하는 로컬 설정. 값은 출력하거나 저장하지 않습니다."""
import os
import re
from pathlib import Path

from dotenv import dotenv_values

# 공통 제공 코드입니다. 현재 터미널 위치와 관계없이 선택한 난이도 폴더만 봅니다.
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
KEYS = ("NAVER_CLIENT_ID", "NAVER_CLIENT_SECRET", "SOCRATA_APP_TOKEN", "SEC_CONTACT_EMAIL")


def setting(key):
    if key not in KEYS:
        raise KeyError("지원하지 않는 설정 항목입니다.")
    value = os.getenv(key, "").strip()
    if not value and ENV_FILE.is_file():
        try:
            items = dotenv_values(ENV_FILE, encoding="utf-8-sig", interpolate=False)
        except (OSError, UnicodeError):
            raise ValueError(".env 파일의 읽기 권한과 UTF-8 인코딩을 확인하세요.") from None
        value = (items.get(key) or "").strip()
    if value and (not value.isascii() or not value.isprintable() or " " in value):
        raise ValueError(f"{key}에 공백 또는 HTTP 헤더에 쓸 수 없는 문자가 있습니다.")
    return value


def email_ok(value):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value))
