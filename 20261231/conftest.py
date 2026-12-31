"""난이도별로 같은 모듈 이름을 쓰므로 공통 경로에서 pytest 수집을 막는다."""
from pathlib import Path
import pytest


def pytest_sessionstart(session):
    # 각 난이도와 day09_demo의 pytest.ini에서 모듈 검색 경로를 지정한다.
    base = Path(__file__).resolve().parent / "Day09"
    cwd = Path.cwd().resolve()
    if cwd in (base.parent, base, base / "mentee", base / "mentor"):
        role = "mentor" if cwd == base / "mentor" else "mentee"
        target = base / role / "01_Basic"
        if target.exists():
            raise pytest.UsageError(
                f"각 난이도는 별도 프로젝트입니다. 예시 · cd {target.relative_to(cwd).as_posix()} "
                "후 python check.py 05 또는 python -m pytest -q"
            )
