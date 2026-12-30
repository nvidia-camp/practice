# 수업 시작 전 / 6교시 · 공통 모델과 입력 파일 검사  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 처음에는 lab.py 상단의 패키지 설치와 .env 준비 후 실행하세요. 6교시에는 5교시 평가 후 다시 검사합니다.
# python assets.py
# 공통 폴더 오류가 나면 아래 명령으로 두 경로가 보이는지 확인하세요. Day08/models를 옮기지 마세요.
# ls ../../models/completed/table/ ../../models/completed/image/

"""실습의 세 모델 묶음을 찾고 인계 파일과 메타데이터를 대조합니다."""
import hashlib
import json
import os
from pathlib import Path
from lab import ROOT

# 실습용 공통 파일을 한 번만 배포합니다. 터미널을 연 경로에 의존하지 않습니다.
SHARED = ROOT.parents[1] / "models"
TABLE = SHARED / "table" / ROOT.name
IMAGE = SHARED / "image"
DEFAULT_POWER = ROOT / "weights"
COMPLETED = SHARED / "completed"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_obj(path):
    if not path.is_file():
        raise FileNotFoundError(f"{path} 파일을 찾지 못했습니다. ZIP 전체와 .env 경로를 확인하세요.")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def checked(path, expected):
    if not path.is_file() or not expected or sha(path) != expected:
        raise ValueError(f"{path.name}의 파일 또는 SHA-256이 다릅니다. 같은 실행의 묶음을 사용하세요.")


def resolve(value, default):
    path = Path(value).expanduser() if value else default
    return path if path.is_absolute() else ROOT / path


def bundle(task, override=None):
    # 기준 입력은 해당 체크포인트와 같이 전달된 파일을 사용합니다.
    if task == "table":
        home, weight, sample, manifest = COMPLETED / "table", "frozen.pt", "dry_bean.json", "day30_manifest.json"
        var, ref = "TABLE_PT", "TABLE_JSON"
    else:
        home, weight, sample, manifest = COMPLETED / "image", "best.pt", "chelsea.png", "image_manifest.json"
        var, ref = "IMAGE_PT", "IMAGE_FILE"
    pt = resolve(override or os.getenv(var), home / weight)
    example = resolve(None if override else os.getenv(ref), pt.parent / sample)
    meta = read_obj(pt.parent / manifest)
    for file, key in [(pt, weight), (example, sample)]:
        checked(file, meta["files"][key])
    return pt, example, meta


def check_contract(table, image, tm, im):
    # 가중치 크기가 같아도 열/범주 순서가 다르면 전혀 다른 예측이 됩니다.
    for key in ("level", "columns", "classes", "selected", "purpose", "training_approved"):
        if tm[key] != table[key]:
            raise ValueError(f"표 인계 명세의 {key} 항목이 다릅니다.")
    if tm["dataset_sha256"] != table["digest"] or len(tm["columns"]) != 16 or len(tm["classes"]) != 7:
        raise ValueError("Dry Bean의 자료 지문, 16개 특성과 7개 품종을 확인하세요.")
    cfg = image["config"]
    if im["dataset_sha256"] != cfg["digest"] or any(im[k] != cfg[k] for k in ("classes", "transform", "level")):
        raise ValueError("사진 자료 지문, 범주 순서 또는 평가 변환이 다릅니다.")
    if image["mode"] == "project":
        if any(im.get(k) != image.get(k) for k in ("width", "blocks", "architecture")):
            raise ValueError("사진 모델의 구조 또는 너비가 명세와 다릅니다.")
    if im["mode"] != image["mode"] or im["epoch"] != image["epoch"]:
        raise ValueError("이미지 체크포인트의 구조 또는 회차가 다릅니다.")


def power_choice(kind=None, folder=None):
    # 인수로 받은 이름은 8교시의 교차 검증을 위해 가장 먼저 적용합니다.
    auto = ROOT / "run4"
    chosen = folder or os.getenv("POWER_DIR")
    root = resolve(chosen, auto if auto.exists() else DEFAULT_POWER)
    # 내 학습 폴더는 자동 선택과 명시적 지정 모두 같은 평가 확인을 거칩니다.
    # 동료가 보내는 manifest 묶음은 handoff.receive에서 따로 검증합니다.
    exchange = folder is not None and (root/"manifest.json").is_file() and not (root/"scores.json").exists()
    personal = root.resolve() != DEFAULT_POWER.resolve() and not exchange
    if personal and not (root / "test.json").is_file():
        raise ValueError(f"{root}의 test.json이 없습니다. 5교시 --final을 마치거나 POWER_DIR=weights로 시연하세요.")
    scores = read_obj(root / "scores.json") if (root / "scores.json").is_file() else None
    name = (kind or os.getenv("POWER_MODEL") or "selected").lower()
    if name == "selected":
        if not scores:
            raise ValueError("선택에 필요한 scores.json이 없습니다. 교차 실습은 handoff.py verify를 사용하세요.")
        name = scores["winner"]
    if name not in ("rnn", "lstm", "transformer"):
        raise ValueError("POWER_MODEL은 selected, rnn, lstm, transformer 중 하나입니다.")
    if scores:
        checked(ROOT / "power.csv", scores["data_sha256"])
        checked(root / (name + ".pt"), scores["files"].get(name + ".pt"))
        if personal and read_obj(root / "test.json")["winner"] != scores["winner"]:
            raise ValueError("검증과 시험에 기록된 선정 모델이 다릅니다.")
    elif not exchange:
        raise ValueError("POWER_DIR에는 모델과 scores.json이 함께 있어야 합니다.")
    return root, name


if __name__ == "__main__":
    # 첫 교시에 아직 TODO가 남아 있어도 자료와 설치 상태를 점검할 수 있습니다.
    import torch
    import torchvision
    import langchain_core
    import fastapi
    import httpx
    import uvicorn
    from PIL import Image
    tp, sample, tm = bundle("table")
    ip, photo, im = bundle("image")
    if set(read_obj(sample)) != set(tm["columns"]):
        raise ValueError("기준 표의 열 목록을 확인하세요.")
    with Image.open(photo) as pic:
        pic.verify()
    root, name = power_choice()
    print("Dry Bean", tm["level"], len(tm["columns"]), "열", len(tm["classes"]), "종", (os.getenv("TABLE_MODEL") or "project"), "· 기존 선정", tm["selected"])
    print("사진", im["mode"], len(im["classes"]), "종", im["sample"])
    print("전력", root.name, name, "· CUDA", torch.cuda.is_available())
    print("기준 입력과 가중치 지문 확인 완료 · 실제 추론 대조는 6교시에 합니다.")
