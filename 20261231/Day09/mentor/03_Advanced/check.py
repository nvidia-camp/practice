"""과제 경계를 검사하고 지정한 교시를 실행합니다. 외부 API는 호출하지 않습니다."""
import argparse
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parent
EXTRA_LESSONS = (3, 5)
TEST_FILE = BASE / "graph09/tests/test_graph09.py"
MIN_TESTS = 37  # 전체 실행에서 통과해야 할 최소 테스트 수


def read(name):
    return json.loads((BASE / name).read_text(encoding="utf-8-sig"))


def inspect_task(task):
    path = BASE / task["file"]
    identifier = task["id"]
    if not path.is_file():
        return "파일이 없습니다."
    try:
        code = path.read_text(encoding="utf-8-sig")
    except UnicodeError:
        return "파일 인코딩을 확인하세요. VS Code에서 UTF-8로 다시 저장하세요."
    except OSError:
        return "파일 위치와 읽기 권한을 확인하세요."
    start = "# BEGIN " + identifier
    end = "# END " + identifier
    if code.count(start) != 1 or code.count(end) != 1 or code.index(start) > code.index(end):
        return "BEGIN·END 주석을 원래대로 복구하세요."
    try:
        tree = ast.parse(code, filename=str(path))
    except SyntaxError as exc:
        return f"{exc.lineno}행 문법 오류 · {exc.msg}"
    first = code[:code.index(start)].count("\n") + 1
    last = code[:code.index(end)].count("\n") + 1
    region = [n for n in ast.walk(tree) if isinstance(n, ast.stmt) and first < n.lineno < last]
    if not region:
        return "코드를 작성하세요."
    if any(isinstance(n, ast.Name) and n.id == "NotImplementedError" and
           first < n.lineno < last for n in ast.walk(tree)):
        return "미완성 · raise NotImplementedError 줄을 구현 코드로 교체하세요."
    if all(isinstance(n, ast.Pass) or (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))
           for n in region):
        return "pass, 문자열 또는 ... 자리에 실제 코드를 작성하세요."
    return None


def check_suite():
    # 다른 프로젝트의 동명 테스트 파일을 가져오면 검사 대상이 바뀔 수 있습니다.
    # 실행 전 배포본의 핵심 테스트 이름을 확인하고 실행 뒤 통과한 건수도 확인합니다.
    try:
        tree = ast.parse(TEST_FILE.read_text(encoding="utf-8-sig"))
    except (OSError, SyntaxError, UnicodeError) as exc:
        print(f"5교시 테스트 파일 확인 필요 · {TEST_FILE.name} · {exc}")
        return False
    names = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    missing = [f"TC-{i:02}" for i in range(1, 9)
               if not any(name.startswith(f"test_tc{i:02}_") for name in names)]
    if missing:
        print("필수 테스트 누락 ·", ", ".join(missing))
        print(f"{TEST_FILE.relative_to(BASE)}의 변경 내용을 백업한 뒤 배포본과 대조하세요.")
        print("강의 시연 예제는 실습 폴더 밖에 따로 저장하세요.")
        return False
    return True


def execute(args):
    # 교시마다 새 프로세스를 띄우므로 한 교시에서 오류가 나도 다음 교시를 검사할 수 있다.
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
               LANGCHAIN_TRACING_V2="false", LANGSMITH_TRACING="false")
    env.pop("PYTHONOPTIMIZE", None)
    # 자동 채점은 전체 테스트를 실행하며 실제 보고서 서버를 선택하지 않습니다.
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("ALLOW_REPORT_LIVE", None)
    env.pop("REPORT_BASE_URL", None)
    try:
        process = subprocess.run([sys.executable, *args], cwd=BASE, env=env, timeout=90,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        print("시간 초과 · 조건 분기와 종료 조건을 확인하세요.")
        return False
    if process.returncode:
        print(process.stdout[-2200:])
        return False
    if args[:2] == ["-m", "pytest"]:
        print(process.stdout.strip())
        total = re.search(r"\b(\d+) passed\b", process.stdout)
        if not total or int(total[1]) < MIN_TESTS:
            print(f"5교시는 배포본의 {MIN_TESTS}개 검사가 모두 필요합니다. 테스트 파일을 확인하세요.")
            return False
    return True


def main():
    parser = argparse.ArgumentParser(
        description="교시별 검사 · python check.py --lesson 1  /  전체 검사 · python check.py --all"
    )
    parser.add_argument("number", type=int, nargs="?", choices=range(1, 6), help="교시 번호 (1~5)")
    select = parser.add_mutually_exclusive_group()
    select.add_argument("--lesson", type=int, choices=range(1, 6), help="한 교시만 검사")
    select.add_argument("--all", action="store_true", help="1~5교시 모두 검사 (기본)")
    parser.add_argument("--scan", action="store_true", help="작성 위치와 미완성 코드만 검사")
    args = parser.parse_args()
    if args.number is not None and (args.lesson is not None or args.all):
        parser.error("교시 번호, --lesson, --all 중 한 가지 방식만 사용하세요.")
    selected = args.lesson or args.number
    tasks = read("tasks.json")
    lessons = read("lessons.json")
    failed = []
    for entry in lessons:
        n = entry["lesson"]
        if selected and selected != n:
            continue
        items = [t for t in tasks if t["lesson"] == n]
        problems = []
        for task in items:
            msg = inspect_task(task)
            if msg:
                problems.append(f"  {task['id']}  {task['file']} · {msg}")
        if problems:
            print(f"[미완성] {n:02}교시 · {len(problems)}/{len(items)}문항")
            print(*problems, sep="\n")
            failed.append(n)
            continue
        if args.scan:
            print(f"[작성 위치 확인] {n:02}교시 · {len(items)}문항")
            continue
        # 1·2·5교시의 두 파일은 서로 독립된 프로세스로 실행합니다.
        ok = n != 5 or check_suite()
        if ok:
            for filename in entry["files"]:
                if not execute([filename]):
                    print(f"실행 확인 필요 · {filename}")
                    ok = False
                    break
        if ok and n in EXTRA_LESSONS:
            # 기본 예제와 다른 입력이나 잘못된 응답으로 예외 처리를 검사합니다.
            ok = execute(["_lesson_checks.py", str(n)])
        if n == 5 and ok:
            ok = execute(["-m", "pytest", "-q", "-p", "no:cacheprovider"])
        if not ok:
            failed.append(n)
        print(f"[{'통과' if ok else '재확인'}] {n:02}교시 · {' → '.join(entry['files'])}", flush=True)
    if failed:
        print("확인이 필요한 교시", ", ".join(map(str, failed)))
        raise SystemExit(1)
    print("작성 위치 검사를 마쳤습니다." if args.scan else "선택한 범위의 기본 실행 검사를 통과했습니다. 실제 API는 별도로 확인하세요.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("검사할 때는 -O 옵션과 PYTHONOPTIMIZE 설정을 제거하세요.")
    main()
