"""실행 없이 교시별 미구현 위치와 파이썬 문법 오류를 찾습니다."""

import argparse
import ast
from pathlib import Path
import re
import json

ROOT = Path(__file__).resolve().parent


def inspect_tasks(through=8, *, start=1, root=ROOT):
    """해당 교시의 과제 파일만 읽습니다. 설명 주석의 TODO 표기는 검사 대상에서 제외합니다."""
    root = Path(root)
    index = json.loads((root / "exercise_index.json").read_text(encoding="utf-8-sig"))
    entries = [e for e in index if start <= e["period"] <= through]
    issues = []
    for name in sorted({e["file"] for e in entries}):
        try:
            text = (root / name).read_text(encoding="utf-8-sig")
            tree = ast.parse(text, filename=name)
        except SyntaxError as exc:
            issues.append(f"{name} {exc.lineno}행 · 문법 오류 — {exc.msg}")
            continue
        except (OSError, UnicodeError):
            issues.append(f"{name} · 파일의 위치와 UTF-8 인코딩을 확인하세요.")
            continue
        lines = text.splitlines()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Raise):
                continue
            exc = node.exc
            func = exc.func if isinstance(exc, ast.Call) else exc
            if not isinstance(func, ast.Name) or func.id != "NotImplementedError":
                continue
            tag = re.search(r"20261221-[BIA]-\d{2}-\d{2}", ast.get_source_segment(text, node) or "")
            issues.append(f"{tag[0] if tag else '미구현'}  {name}  {node.lineno}행")
        # 예외만 pass나 ...으로 바꾼 경우도 찾아냅니다. 주석 자체는 지워도 됩니다.
        for i, line in enumerate(lines):
            tag = re.search(r"^\s*# TODO (20261221-[BIA]-\d{2}-\d{2})", line)
            if tag:
                first = next(
                    (
                        s.strip()
                        for s in lines[i + 1 :]
                        if s.strip() and not s.lstrip().startswith("#")
                    ),
                    "",
                )
                block = []
                begin = "# BEGIN " + tag[1]
                end = "# END " + tag[1]
                for row in lines[i + 1 :]:
                    if row.strip() == end:
                        break
                    block.append(row.strip())
                empty = begin in block and not any(s and not s.startswith("#") for s in block)
                if empty or first.split("#")[0].strip() in ("pass", "...", ""):
                    issues.append(f"{tag[1]}  {name}  {i + 1}행 · 빈 구현")
    return len(entries), sorted(issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--through",
        type=int,
        choices=range(1, 9),
        default=8,
        metavar="N",
        help="1교시부터 N교시까지 점검합니다.",
    )
    args = parser.parse_args()
    count, issues = inspect_tasks(args.through)
    print(f"1~{args.through}교시 · 과제 {count}개 · 확인할 위치 {len(issues)}곳")
    if issues:
        print("\n".join(issues))
        print("해당 위치에 코드를 작성한 뒤 미구현 예외 줄을 지우고 다시 확인하세요.")
        raise SystemExit(1)
    print("미구현 표시와 문법 오류가 없습니다. 대표 명령으로 동작과 산출물도 확인하세요.")


if __name__ == "__main__":
    main()
