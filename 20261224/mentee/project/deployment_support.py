"""Day05 배포 설정 전용. 두 app 패키지를 섞지 않는다."""
import json, os, re
from pathlib import Path
MODELS = {"e5": "intfloat/multilingual-e5-small", "reranker": "BAAI/bge-reranker-v2-m3"}
CONTRACT = Path(os.environ.get("MODEL_CONTRACT", "/app/runtime/model_contract.json"))

def device_name():
    # 환경변수로 명시한 장치만 사용. GPU 실패를 CPU 성공으로 숨기지 않는다.
    name = os.environ.get("DEVICE", "cpu")
    if name not in ("cpu", "cuda:0"):
        raise ValueError("DEVICE must be cpu or cuda:0")
    return name

def check_device(name):
    import torch
    if name not in ("cpu", "cuda:0"):
        raise ValueError("invalid DEVICE")
    if name == "cuda:0" and not (torch.cuda.is_available() and torch.cuda.device_count() >= 1):
        raise RuntimeError("CUDA is not available")
    # 작은 교육용 서버에서 과도한 CPU 스레드 사용을 피한다.
    torch.set_num_threads(2)
    return name

def read_contract(path=CONTRACT):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("format") != 1 or data.get("dimension") != 384 or data.get("normalize") is not True:
        raise ValueError("invalid model contract")
    if data.get("document_prefix") != "passage: " or data.get("query_prefix") != "query: ":
        raise ValueError("invalid prefix")
    for key, model in MODELS.items():
        item = data[key]
        if item["id"] != model or not re.fullmatch(r"[0-9a-f]{40}", item["revision"]):
            raise ValueError("invalid model revision")
    return data

def revision_for(key):
    return read_contract()[key]["revision"]
