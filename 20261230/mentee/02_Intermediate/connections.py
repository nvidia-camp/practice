# 6교시 · 표·사진 연결 명령이 공통으로 사용하는 모듈  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 6교시 과제를 마친 뒤 아래 진입 파일로 확인하세요. --save를 생략하면 연결 설정을 바꾸지 않습니다.
# python connect_project.py --bundled
# python connect_cnn.py --bundled
# 이 파일의 main을 위 두 명령이 호출합니다. 설정 저장과 개인 경로는 각 진입 파일 상단을 보세요.

"""6교시. 동봉본 또는 개인 학습 결과를 읽고 기준 요청의 재현에 성공한 설정만 저장합니다."""
import argparse
import json
import os
from pathlib import Path
from lab import ROOT, require, save_result
from assets import TABLE, IMAGE, COMPLETED, bundle, sha


def apply_settings(file, options):
    # 날짜별로 따로 저장해 표 모델을 바꾸어도 사진 모델 설정은 유지합니다.
    # Windows에서도 / 를 쓰고, 공백·한글이 들어간 경로는 따옴표로 묶습니다.
    lines = ["# Day08 · 검산을 통과한 개인 설정. 배포하지 마세요."]
    for key, value in options.items():
        lines.append(f"{key}=" + json.dumps(value, ensure_ascii=False))
    temp = file.with_suffix(".tmp")
    temp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    temp.replace(file)


def connect(task):
    table = task == "table"
    dest = ROOT / ("day06.local.env" if table else "day07.local.env")
    folder = "outputs/dry_bean/run01" if table else "runs/day30_project"
    parser = argparse.ArgumentParser(description="개인 인계 폴더 또는 완성 모델을 검사합니다.")
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("folder", nargs="?", type=Path, help=f"개인 {folder} 폴더")
    choices.add_argument("--bundled", action="store_true", help="수업에서 학습한 완성 잔차망")
    choices.add_argument("--legacy", action="store_true", help="비교용 초기 선정 모델")
    choices.add_argument("--reset", action="store_true", help="이 날짜의 저장 설정만 해제")
    parser.add_argument("--selected", action="store_true", help="개인 폴더의 이전 선정 모델 검사")
    parser.add_argument("--device", choices=("cpu","cuda"), default="cpu")
    parser.add_argument("--save", action="store_true", help="다음 실행에도 적용")
    args = parser.parse_args()
    if args.reset:
        if args.save or args.selected:
            parser.error("--reset은 단독으로 실행하세요.")
        if dest.exists():
            backup = dest.with_suffix(".env.off")
            if backup.exists() and backup.read_bytes()!=dest.read_bytes():
                from datetime import datetime
                backup = dest.with_suffix(".env." + datetime.now().strftime("%Y%m%d%H%M%S%f") + ".off")
            dest.replace(backup)
        print(dest.name, "설정 해제 · 다음 실행은 터미널 변수, .env, 동봉 기본값 순서입니다.")
        return
    if args.selected and not args.folder:
        parser.error("--selected는 개인 선정 폴더와 함께 사용하세요. 동봉 비교본은 --legacy입니다.")
    require(6)
    import torch
    from ai_core import Core, samples, Table
    torch.set_num_threads(2)
    root = COMPLETED/task
    if args.legacy:
        root = TABLE if table else IMAGE
    if args.folder is not None:
        root = args.folder.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"폴더를 확인하세요. 파일명이 아닌 {folder} 경로가 필요합니다. 동봉본은 --bundled로 선택하세요.")
    selected = args.legacy or args.selected
    if table:
        values = dict(TABLE_PT=(root/"frozen.pt").as_posix(), TABLE_JSON=(root/"dry_bean.json").as_posix(),
                      TABLE_MODEL="selected" if selected else "project", TABLE_DEVICE=args.device)
    else:
        values = dict(IMAGE_PT=(root/"best.pt").as_posix(), IMAGE_FILE=(root/"chelsea.png").as_posix(),
                      IMAGE_DEVICE=args.device)
    # 인수는 이 Python 프로세스의 검산에만 사용합니다. --save 전에는 디스크 설정을 바꾸지 않습니다.
    os.environ.update(values)
    pt, sample_file, manifest = bundle(task)
    if not table and (manifest["mode"] == "project") == selected:
        raise ValueError("내 CNN은 runs/day30_project, 채택 모델은 runs/day30 폴더와 --selected를 함께 사용하세요.")
    core = Core()
    req = samples()[0 if table else 1]
    pred = core.invoke(req)
    info = core.info()[task]
    proof = dict(passed=True, prediction=pred)
    if table:
        backwards = Table(task="table", values=dict(reversed(list(req.values.items()))))
        if core.invoke(backwards) != pred:
            raise ValueError("열 순서에 따라 결과가 달라집니다. 입력을 columns 순서로 재배열하세요.")
        proof["reversed_keys_match"] = True
        if not selected and pred["model"] != "project":
            raise ValueError("개인 잔차망 B 선택 여부를 확인하세요.")
    else:
        ref = manifest["sample"]
        if pred["label"] != ref["label"] or abs(pred["score"] - ref["score"]) > 1e-4:
            raise ValueError("기준 라벨·점수 재현 실패. 전처리와 모델을 확인하고 --device cpu로 다시 검사하세요.")
        proof["reference"] = ref
    if not 0 <= pred["score"] <= 1:
        raise ValueError("Softmax 점수를 확인하세요.")
    proof[task] = info
    prefix = "project" if table else "cnn"
    save_result(prefix+"_request",req.model_dump(mode="json"))
    save_result(prefix+"_check",proof)
    if args.save:
        apply_settings(dest, values)
        print("저장", dest.name, "· 터미널에서 직접 설정한 환경 변수가 우선합니다. 서버는 다시 시작하세요.")
    print(json.dumps(proof, ensure_ascii=False, indent=2))


def main(task):
    try:
        connect(task)
    except (OSError, KeyError, RuntimeError, ValueError, TypeError) as exc:
        raise SystemExit(f"연결 중단 · {exc}\n경로와 같은 실행에서 가져온 세 파일을 확인하세요. 저장 전이면 기존 설정이 유지됩니다.") from None
