"""실험 기록과 환경 확인. 보고서 본문은 프로그램이 건드리지 않습니다."""
import csv
import json
import platform
import random
from pathlib import Path
from datetime import datetime
import numpy as np
import sklearn
import torch
import config as C


def device():
    if C.DEVICE not in ("cpu", "cuda"):
        raise SystemExit('.env에서 DEVICE=auto, cuda 또는 cpu로 설정하세요.')
    if C.DEVICE == "cuda" and not torch.cuda.is_available():
        raise SystemExit("CUDA를 찾지 못했습니다. 00_시작하기.md의 GPU 점검을 먼저 진행하세요.")
    return torch.device(C.DEVICE)


def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(1)


def sync():
    if C.DEVICE == "cuda":
        torch.cuda.synchronize()


def output():
    if not C.RUN_NAME or Path(C.RUN_NAME).name != C.RUN_NAME or C.RUN_NAME in (".", ".."):
        raise SystemExit("RUN_NAME에는 run01 같은 폴더 이름 하나를 쓰세요.")
    C.OUT.mkdir(parents=True, exist_ok=True)
    return C.OUT


def write_json(name, obj):
    p = output() / name
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    tmp.replace(p)


def save_csv(name, rows):
    path = output() / name
    try:
        with path.open("w", encoding="utf-8-sig", newline="") as fp:
            w = csv.DictWriter(fp, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    except PermissionError as e:
        raise SystemExit(f"Excel에서 {path.name}을 닫고 다시 실행하세요.") from e


def save_pt(name, data):
    p = output() / name
    temp = p.with_suffix(".tmp")
    torch.save(data, temp)
    temp.replace(p)


def settings():
    return dict(purpose="classroom", training_approved=False, recorded_at=datetime.now().astimezone().isoformat(timespec="seconds"),
                level=C.LEVEL, dataset=Path(C.DATA_PATH).name, seed=C.SEED,
                batch_size=C.BATCH_SIZE, epochs=C.EPOCHS, lr=C.LEARNING_RATE,
                run=C.RUN_NAME, split_seed=42, device=C.DEVICE,
                gpu=torch.cuda.get_device_name(0) if C.DEVICE == "cuda" else None,
                torch=str(torch.__version__), python=platform.python_version(),
                sklearn=sklearn.__version__, numpy=np.__version__)


def note(lesson, text):
    print(f"\n[{lesson}교시] {text}\n실험 기록 폴더 → {output()}", flush=True)
    print("VS Code에서 실험노트.md를 열고 표시된 칸만 작성하세요. 결과 파일은 직접 편집하지 않습니다.\n", flush=True)
