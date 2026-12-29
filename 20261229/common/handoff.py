"""8교시 · 두 모델의 상태, 검증 기록, 사진과 인계 명세를 각각 확인합니다."""
import shutil
import torch
from PIL import Image
from torchvision import transforms as T
from support import digest, read_json, write_json, new_model, TRANSFORM, ROOT
from course import LEVEL


def _copy(src, dest):
    # 중단된 복사를 완성할 때만 임시 파일을 교체합니다. 다른 학생의 모델을 덮어쓰지 않습니다.
    if dest.is_file():
        if digest(src) != digest(dest):
            raise ValueError(f"기존 {dest}의 내용이 다릅니다. 기존 인계 폴더를 보관한 뒤 다시 실행하세요.")
        return
    temporary = dest.with_suffix(dest.suffix + ".tmp")
    shutil.copyfile(src, temporary)
    if digest(temporary) != digest(src):
        raise OSError("인계 파일 복사 확인에 실패했습니다.")
    temporary.replace(dest)


def _export(out, plan, row, dest, photo, sample):
    run = row["run"]
    if not run or not all(c.isalnum() or c in "_-" for c in run):
        raise ValueError("실행 이름이 올바르지 않습니다.")
    src = out / run
    cfg = plan["config"]
    file = src / "best.pt"
    if (read_json(src / "test.json")["best"] != row or
            digest(file) != plan["hashes"][run] or
            read_json(src / "history.json")["checkpoint_hash"] != plan["hashes"][run]):
        raise ValueError(f"{run}의 체크포인트와 평가 기록이 일치하지 않습니다.")
    ck = torch.load(file, map_location="cpu", weights_only=True)
    if (cfg != ck["config"] or cfg["level"] != LEVEL or cfg["transform"] != TRANSFORM or
            ck["mode"] != row["mode"] or ck["epoch"] != row["epoch"]):
        raise ValueError("체크포인트의 난이도, 입력 변환, 회차 또는 전략이 맞지 않습니다.")
    meta = {}
    if ck["mode"] == "project":
        meta = {k: ck[k] for k in ("architecture", "width", "blocks")}
        if meta["architecture"] != "MyCNN_v4" or meta["blocks"] != 2:
            raise ValueError("프로젝트 모델의 구조가 다릅니다.")
    net = new_model(len(cfg["classes"]), ck["mode"], restore=True, width=ck.get("width"))
    net.load_state_dict(ck["state"], strict=True)
    net.eval()
    with torch.inference_mode():
        prob, idx = net(sample).softmax(1)[0].max(0)
    dest.mkdir(exist_ok=True)
    for item in (file, photo):
        _copy(item, dest / item.name)
    prediction = dict(label=cfg["classes"][idx.item()], score=round(prob.item(), 6))
    write_json(dest / "image_manifest.json", dict(
        run=run, mode=ck["mode"], level=LEVEL, epoch=ck["epoch"], classes=cfg["classes"],
        transform=TRANSFORM, dataset_sha256=cfg["digest"], **meta,
        source="scikit-image data.chelsea · 12/18 관찰용 원본 · https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.chelsea",
        files={p: digest(dest / p) for p in ("best.pt", "chelsea.png")}, sample=prediction))
    print("12/30 인계 완료", dest, run, prediction)


def export_selected(out, *, committing=False):
    if not (out / "selection.json").is_file():
        raise ValueError("compare와 test를 먼저 마치세요.")
    plan = read_json(out / "selection.json")
    if "project" not in plan or "hashes" not in plan:
        raise ValueError("이전 버전의 결과입니다. 새 실험 폴더에서 두 모델을 준비하세요.")
    if not committing:
        lock = out / ("test_" + plan["config"]["digest"] + ".json")
        if not lock.exists() or read_json(lock).get("hashes") != plan["hashes"]:
            raise ValueError("평가 저장이 끝나지 않았습니다. 원래의 test 명령을 다시 실행하세요.")
    photo = ROOT / "chelsea.png"
    # 시험 사진을 인계용 샘플로 사용하지 않습니다. 동일한 관찰 사진을 한 번만 변환합니다.
    tf = T.Compose([T.Resize(256), T.CenterCrop(224), T.ToTensor(),
                    T.Normalize([.485, .456, .406], [.229, .224, .225])])
    with Image.open(photo) as im:
        sample = tf(im.convert("RGB")).unsqueeze(0)
    for key, name in [("best", "day30"), ("project", "day30_project")]:
        _export(out, plan, plan[key], out / name, photo, sample)
