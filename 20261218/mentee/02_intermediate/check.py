"""python check.py 1  /  python check.py  /  python check.py --all"""

import argparse
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from common import progress
from common.progress import ROOT, select, pending, problem


def main():
    p = argparse.ArgumentParser(
        description="교시별 코드 검사 · 외부 요청 없이 제공 파일과 모의 응답을 사용합니다."
    )
    p.add_argument(
        "hour",
        type=int,
        nargs="?",
        choices=range(1, 6),
        help="교시 생략 시 전체 필수 과제를 검사합니다.",
    )
    g = p.add_mutually_exclusive_group()
    g.add_argument("--extra", action="store_true", help="선택 과제만 점검합니다.")
    g.add_argument("--all", action="store_true", help="선택 과제를 포함합니다.")
    p.add_argument(
        "--list", action="store_true", help="코드를 실행하지 않고 현재 작성 위치를 확인합니다."
    )
    a = p.parse_args()
    tasks = select(a.hour, "all" if a.all or a.list else "extra" if a.extra else "required")
    if a.list:
        print("‘작성됨’은 예외 표시가 사라졌다는 뜻입니다. 이어서 동작을 검사하세요.")
        for t in tasks:
            print(
                f"{t['hour']}교시 {'선택' if t['extra'] else '필수'} {t['id']} · {t['title']} · {t['file']} · {problem(t) or '작성됨'}"
            )
        return 0
    if not tasks:
        print("지정한 범위에는 선택 과제가 없습니다.")
        return 0
    if a.hour == 5 and not a.extra:
        # 5교시는 두 API 모듈과 웹 추출 함수를 실제로 조합합니다.
        tasks = select(3) + select(4) + tasks
        print("5교시는 3·4교시의 필수 작성 구간도 확인합니다.")
    errors = pending(tasks)
    if errors:
        print(f"검사 대상 {len(tasks)}개 중 확인할 곳 {len(errors)}개")
        print(*errors, sep="\n")
        print("BEGIN과 END는 남기고 예외 한 줄을 같은 들여쓰기의 코드로 바꾸세요.")
        return 1
    print(f"작성 구간 {len(tasks)}개 확인 · 동작 검사 시작", flush=True)
    sys.path.insert(0, str(ROOT / "tests"))
    # 다른 교시를 따로 검사할 때는 1교시 작성 중의 문법 오류가 영향을 주지 않도록 합니다.
    progress.include_statistics = a.hour is None and not a.extra
    loader = unittest.TestLoader()
    with patch(
        "socket.socket.connect",
        side_effect=AssertionError("실습 검사 중에는 외부 접속을 하지 않습니다."),
    ):
        if a.hour == 1:
            # 통계 실습에는 표준 라이브러리만 필요합니다. 수집용 패키지는 2교시부터 사용합니다.
            from importlib import import_module

            stats = import_module("01_statistics.test_statistics")
            suite = loader.loadTestsFromTestCase(stats.Step1)
        elif a.hour is None and not a.extra:
            progress.only_core = not a.all
            if a.all:
                suite = loader.discover(str(ROOT / "tests"))
            else:
                # 선택 과제의 구현 상태가 필수 완료 판정에 영향을 주지 않게 분리합니다.
                sys.path.insert(0, str(ROOT / "tests"))
                units = ["test_contracts", "test_own_data", "test_steps.Required"]
                units.extend("test_steps.Step" + str(i) for i in range(1, 6))
                if (ROOT / "tests/test_advanced.py").is_file():
                    units.append("test_advanced")
                suite = loader.loadTestsFromNames(units)
        else:
            # 핵심 코드만 검사할 때 선택 실습 파일은 import하지 않습니다.
            classes = sorted({("Extra" if t["extra"] else "Step") + str(t["hour"]) for t in tasks})
            suite = loader.loadTestsFromNames(["test_steps." + c for c in classes])
        with redirect_stdout(StringIO()):
            result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun == len(result.skipped):
        print("실패한 검사 이름의 과제 번호와 오류 메시지를 확인하세요.")
        return 1
    if (a.all or a.extra) and result.skipped:
        print("선택 과제 중 실행되지 않은 검사가 있습니다.")
        return 1
    print(f"동작 검사 통과 {result.testsRun - len(result.skipped)}건")
    if not a.all and not a.extra and select(a.hour, "extra"):
        print("선택 과제는 이번 검사에서 제외했습니다. 함께 점검하려면 --all을 추가하세요.")
    if a.hour == 1:
        print("결과 저장 명령 · python 01_statistics/01_statistics.py")
    else:
        print("실제 수집 결과는 본인 실행 기록에서 따로 확인하세요.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
