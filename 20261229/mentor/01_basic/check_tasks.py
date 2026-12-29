"""Python 표준 라이브러리로 문법과 미완성 표시를 찾습니다. 정답 판정은 실제 실행으로 합니다."""

import ast
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def problems(hour):
    files = list(ROOT.glob(f"s{hour:02}_*.py"))
    if len(files) != 1:
        return [f"{hour}교시 파일을 한 개만 두세요. s{hour:02}_*.py"]
    if hour == 7:
        files.append(ROOT / "my_cnn.py")
    return [message for file in files for message in file_problems(file)]


def file_problems(file):
    if not file.is_file():
        return [f"{file.name} 파일이 없습니다. 해당 난이도 폴더를 확인하세요."]
    try:
        tree = ast.parse(file.read_text(encoding="utf-8-sig"))
    except SyntaxError as exc:
        return [f"{file.name} {exc.lineno}행 문법 오류 · {exc.msg}"]
    def unfinished(n):
        return getattr(n, "id", None) == "NotImplementedError"

    return [
        f"{file.name} {n.lineno}행 · "
        + (str(n.exc.args[0].value) if isinstance(n.exc, ast.Call) and n.exc.args
           and isinstance(n.exc.args[0], ast.Constant) else "미완성 줄을 실제 코드로 교체하세요.")
        for n in ast.walk(tree)
        if isinstance(n, ast.Raise)
        and (unfinished(n.exc) or (isinstance(n.exc, ast.Call) and unfinished(n.exc.func)))
    ]


def check(*hours):
    errors = sum((problems(hour) for hour in hours), [])
    if errors:
        raise SystemExit(
            "아래 표시를 먼저 완성하세요. 안내 주석은 남겨 두어도 됩니다.\n"
            + "\n".join(errors)
        )


if __name__ == "__main__":
    selected = [int(a) for a in sys.argv[1:]] or list(range(1, 9))
    if any(n not in range(1, 9) for n in selected):
        raise SystemExit("교시는 1~8입니다.")
    check(*selected)
    print("미완성 표시와 문법 검사 통과 · 다음은 실제로 실행해 결과를 확인하세요.")
