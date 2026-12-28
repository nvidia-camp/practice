"""저장 후 같은 폴더의 터미널에서 다시 실행하세요. 경로는 이 파일을 기준으로 합니다."""
from pathlib import Path

import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", override=False, interpolate=False, encoding="utf-8-sig")
LEVEL = "Intermediate"
DATA_PATH = "data/custom/dry_bean.csv"  # 또는 data/provided/iris.csv
TARGET_COLUMN = "target"
EXCLUDE_COLUMNS = []              # 예: ["id", "수집일"]  결과를 미리 드러내는 열도 제외
ENCODING = "utf-8-sig"            # 한글 Windows CSV는 필요 시 cp949
TASK_TYPE = "classification"      # 한 행에 정답이 하나인 분류 문제
DEVICE = os.getenv("DEVICE", "auto").strip().lower()
if DEVICE == "auto":
    import torch
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BATCH_SIZE = 128  # 8,125행을 64묶음으로 학습합니다. 마지막은 61행입니다.
EPOCHS = 40
LEARNING_RATE = 0.003
SEED = 42                         # 실험 대표 시드. 자료 분할은 모든 실험에서 42 고정
EXTRA_SEEDS = (14, 7)
PATIENCE = 8                      # Advanced에서 검증 손실이 개선되지 않은 횟수
RUN_NAME = os.getenv("RUN_NAME", "run01").strip()                # 새 시도는 run02 등으로 바꿔 이전 결과를 보존
OUT = ROOT / "outputs" / Path(DATA_PATH).stem / RUN_NAME
