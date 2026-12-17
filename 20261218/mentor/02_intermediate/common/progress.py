"""실습 번호와 작성 구간을 대조합니다. 다른 교시의 모듈은 불러오지 않습니다."""

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = json.loads((ROOT / "tasks.json").read_text(encoding="utf-8"))

only_core = False
include_statistics = True


def select(hour=None, mode="required"):
    return [
        t
        for t in PLAN
        if (hour is None or t["hour"] == hour)
        and (mode == "all" or t["extra"] == (mode == "extra"))
    ]


def problem(task):
    """번호가 남아 있어도 작성 부분에 실제 코드가 있으면 동작 검사로 넘어갑니다."""
    tag = task["id"]
    try:
        source = (ROOT / task["file"]).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as err:
        return f"파일 읽기 실패 ({type(err).__name__})"
    lines = [s.strip() for s in source.splitlines()]
    a, b = f"# BEGIN {tag}", f"# END {tag}"
    if lines.count(a) != 1 or lines.count(b) != 1 or lines.index(a) >= lines.index(b):
        return "원본의 BEGIN과 END 주석을 복구하세요"
    lo, hi = lines.index(a) + 1, lines.index(b) + 1
    try:
        tree = ast.parse(source)
    except SyntaxError as err:
        return f"{err.lineno}행 문법 확인 · {err.msg}"
    body = [v for v in ast.walk(tree) if isinstance(v, ast.stmt) and lo < v.lineno < hi]
    if not body or all(
        isinstance(v, ast.Pass) or (isinstance(v, ast.Expr) and isinstance(v.value, ast.Constant))
        for v in body
    ):
        return f"{lo + 1}행 · 작성 구간이 비어 있습니다"
    for v in body:
        if isinstance(v, ast.Raise) and any(
            (isinstance(w, ast.Name) and w.id == "NotImplementedError")
            or (isinstance(w, ast.Attribute) and w.attr == "NotImplementedError")
            for w in ast.walk(v)
        ):
            return f"{v.lineno}행 · 미작성"
    return ""


def pending(tasks):
    return [
        f"{t['id']}  {t['file']}  {err}  ·  {t['title']}" for t in tasks if (err := problem(t))
    ]


def require(*tags):
    if "-h" in sys.argv or "--help" in sys.argv:
        return
    items = [t for t in PLAN if t["id"] in tags]
    if len(items) != len(set(tags)):
        raise ValueError("실습 번호와 tasks.json을 대조하세요.")
    errors = pending(items)
    if errors:
        raise SystemExit(
            "다음 구간의 예외 한 줄을 코드로 바꾼 뒤 다시 실행하세요.\n" + "\n".join(errors)
        )
