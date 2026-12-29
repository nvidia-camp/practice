"""강의 11쪽과 같은 명령을 쓰는 실습 진입점. 각 교시의 구현은 s01~s08에 있습니다."""

import argparse, sys, random, importlib, os
from dotenv import load_dotenv
from pathlib import Path
import numpy as np
import torch
from course import MODEL, LEVEL, STRATEGIES
from check_tasks import check, problems, ROOT
sys.path.insert(1, str(ROOT.parent.parent / "common"))
from support import weights, locate, loaders


# 같은 Git Bash에서 넘긴 환경 변수와 명시적인 CLI 옵션을 우선합니다.
load_dotenv(ROOT / ".env", override=False, interpolate=False, encoding="utf-8-sig")


def env_path(key):
    value = os.getenv(key, "").strip()
    return (ROOT / Path(value).expanduser()).resolve() if value else None


def simple_name(text):
    if (
        not text
        or text in (".", "..")
        or not all(c.isalnum() or c in "_-" for c in text)
    ):
        raise argparse.ArgumentTypeError(
            "실행 이름에는 글자, 숫자, 밑줄, 하이픈만 사용하세요."
        )
    return text


def main(argv=None):
    p = argparse.ArgumentParser(description=LEVEL + " · 교시별 CNN 실습")
    p.add_argument(
        "mode",
        nargs="?",
        default="probe",
        choices=[
            "probe",
            "s01",
            "s02",
            "s03",
            "s04",
            "check",
            "weights",
            "design",
            "project",
            "handoff",
            "compare",
            "test",
            *STRATEGIES,
        ],
    )
    p.add_argument("--image", type=Path, default=ROOT / "chelsea.png")
    p.add_argument("--root", type=Path, default=env_path("DAY07_DATA"), help="train, valid, test의 상위 폴더")
    p.add_argument("--out", type=Path, default=env_path("DAY07_OUT") or ROOT / "runs")
    p.add_argument("--weights", type=Path, default=env_path("DAY07_WEIGHTS"))
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--epochs", type=int, default=6)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--device", choices=["cuda", "cpu"], default=os.getenv("DEVICE","cuda").strip().lower())
    p.add_argument("--no-flip", action="store_true")
    p.add_argument("--run", type=simple_name)
    p.add_argument(
        "--runs", type=simple_name, nargs="+", help="비교할 실행 이름을 순서대로 나열"
    )
    p.add_argument("--project-run", type=simple_name, help="별도로 학습한 내 CNN의 실행 이름")
    a = p.parse_args(argv)
    if a.mode not in ("compare", "test") and (a.project_run or a.runs):
        p.error("--runs와 --project-run은 compare 또는 test에서 사용하세요.")
    if a.run and a.run.lower() in ("day30", "day30_project"):
        p.error("인계 폴더명은 실행 이름으로 쓸 수 없습니다.")
    if a.device not in ("cuda", "cpu"):
        p.error(".env의 DEVICE는 cuda 또는 cpu입니다.")
    if min(a.batch, a.epochs) < 1 or not 0 <= a.seed < 2**32:
        p.error("배치·회차는 양수이고 시드는 0~2**32-1입니다.")
    random.seed(a.seed)
    np.random.seed(a.seed)
    torch.manual_seed(a.seed)
    torch.set_num_threads(1)
    torch.backends.cudnn.benchmark = False
    if torch.cuda.is_available():
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
    mode = a.mode
    if mode == "handoff":
        from handoff import export_selected
        export_selected(a.out)
        return
    if mode == "weights":
        weights(a.weights)
        print("ResNet18 가중치 SHA-256 일치")
        return
    if mode == "design":
        check(7)
        from my_cnn import design
        design()
        return
    if mode == "probe" or mode.startswith("s0"):
        for hour in range(1, 5) if mode == "probe" else [int(mode[-1])]:
            if mode == "probe" and hour > 1 and problems(hour):
                print(f"{hour}교시부터 미완성입니다. 현재 교시 실행을 마칩니다.")
                return
            check(hour)
            module = next(ROOT.glob(f"s{hour:02}_*.py")).stem
            print("실행", module)
            with torch.no_grad():
                importlib.import_module(module).run(a.image)
        return
    # 아직 작업 중인 뒤 교시에 문법 오류가 있어도 현재 교시는 실행할 수 있도록 늦게 불러옵니다.
    import engine

    if mode in ("compare", "test"):
        check(4, 7, 8)
        if a.runs and len(a.runs) != len(STRATEGIES):
            p.error("실행 이름 순서 " + str(STRATEGIES))
        if mode == "compare":
            engine.compare(a.out, a.runs, project_run=a.project_run or "project", root=a.root)
            return
        if not a.run:
            p.error("test에는 --run으로 채택한 실행 이름을 지정하세요.")
        if (a.out / a.run / "config.json").exists():
            from support import read_json

            a.batch = read_json(a.out / a.run / "config.json")["batch"]
    elif mode in [*STRATEGIES, "project"]:
        check(*([4, 5] if mode == MODEL else [5, 7] if mode == "project" else [5, 6] if mode == "head" else [5, 6, 7]))
        if a.device == "cuda" and not torch.cuda.is_available():
            p.error(
                "CUDA 환경이 아닙니다. VS Code에서 GPU 인터프리터를 확인하세요. 동작 점검에 한해 --device cpu를 사용할 수 있습니다."
            )
        if a.device == "cpu":
            print("CPU 점검 모드 · GPU 측정 결과와 합치지 않습니다.")
        if (a.out / (a.run or mode)).exists():
            p.error("이미 존재하는 실험입니다. --run으로 새 이름을 지정하세요.")
    if mode in [*STRATEGIES, "project"]:
        import s05_train
        from quick_checks import check_step
        check_step(s05_train.train_step)
    sets, signature = loaders(locate(a.root), a.batch, a.seed, not a.no_flip, decode=(mode == "check"))
    if mode == "check":
        print("자료 검사 완료 · CUDA", torch.cuda.is_available(), torch.__version__)
        return
    if mode == "test":
        engine.final(a, sets, signature)
    else:
        engine.train(a, sets, signature, a.out / (a.run or mode))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as err:
        print(f"실행 중단 · {err}", file=sys.stderr)
        raise SystemExit(1) from err
