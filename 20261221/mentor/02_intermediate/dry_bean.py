"""난이도 폴더에서 Git Bash로 실행합니다. 필수 실습은 API 키나 외부 연결을 사용하지 않습니다."""
import argparse
import os
from pathlib import Path
from common.bean_flow import inspect, review, handoff, verify_stage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["inspect", "review", "handoff", "verify"])
    parser.add_argument("--day18", type=Path, help="12/18에 실제로 실행한 난이도 폴더")
    args = parser.parse_args()
    if args.day18 and args.step != "inspect":
        parser.error("--day18은 inspect에서만 사용합니다.")
    try:
        if args.step == "inspect":
            hint = os.getenv("DAY18_LEVEL")
            inspect(args.day18 or (Path(hint) if hint else None))
        elif args.step == "review":
            review()
        elif args.step == "handoff":
            handoff()
        else:
            verify_stage(8)
    except (OSError, ValueError, KeyError, IndexError, TypeError, AssertionError, NotImplementedError) as error:
        print("Dry Bean 점검 중단 ·", str(error)[:450])
        print("1교시 inspect → 3교시 review → 8교시 handoff → verify 순서와 해당 교시의 TODO를 확인하세요.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
