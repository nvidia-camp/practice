"""입출력, 데이터 검사와 실험 기록. 수강생이 수정할 필요가 없습니다."""

import csv, json, hashlib
from pathlib import Path
import torch
from PIL import Image
from torch.utils.data import DataLoader
from torchvision import transforms as T
from torchvision.datasets import ImageFolder
from torchvision.models import resnet18
from sklearn.metrics import f1_score
from course import MODEL

from check_tasks import ROOT
OFFICIAL = "f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec"
NAME = "resnet18-f37072fd.pth"
TRANSFORM = "RGB / Resize 256 / CenterCrop 224 / ImageNet"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, content):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(
        json.dumps(content, ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf8",
    )
    tmp.replace(path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def save_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


BACKBONE = "resnet18_backbone.pt"
BACKBONE_SHA = "8641786e57f4a941ef04fbd8397da1c4eee84e2cfc5e5b723fc380d55cd43064"


def weights(path=None):
    # 동봉본은 fc를 제외한 동결 본체만 담고 있습니다. 10종 분류기의 정답 가중치는 읽지 않습니다.
    if path is None:
        path = next((p for p in (
            Path(__file__).resolve().parent / BACKBONE, ROOT / NAME, ROOT.parent / NAME,
            ROOT.parent.parent / NAME, Path(torch.hub.get_dir()) / "checkpoints" / NAME
        ) if p.is_file()), None)
    if path is None or not path.is_file():
        raise FileNotFoundError("common/resnet18_backbone.pt가 필요합니다. 또는 --weights로 공식 파일을 지정하세요.")
    sha = digest(path)
    if sha not in (OFFICIAL, BACKBONE_SHA):
        raise ValueError("ResNet18 파일의 SHA-256이 다릅니다. 배포 원본 또는 공식 파일을 사용하세요.")
    print("ResNet18", "동봉된 특징 추출부" if sha == BACKBONE_SHA else "공식 전체 모델", sha[:12])
    return torch.load(path, map_location="cpu", weights_only=True)


def new_model(k, mode, path=None, restore=False, width=None):
    if mode == MODEL:
        from s04_model import build
        return build(k)
    if mode == "project":
        from my_cnn import build
        return build(k, width=width)
    net = resnet18(weights=None)
    if restore:
        net.fc = torch.nn.Linear(net.fc.in_features, k)
    else:
        state = weights(path)
        # 원본 1,000종 출력층이 있어도 이 실습에서는 교체합니다. 다른 층은 모두 일치해야 합니다.
        if "fc.weight" in state:
            net.load_state_dict(state, strict=True)
        else:
            miss, extra = net.load_state_dict(state, strict=False)
            if set(miss) != {"fc.weight", "fc.bias"} or extra:
                raise ValueError("특징 추출부와 ResNet18 구조가 일치하지 않습니다.")
        from s06_head import replace_head
        replace_head(net, k)
    return net


def locate(root):
    if root:
        return root.expanduser().resolve()
    where = [
        Path(__file__).resolve().parent / "data",
    ]
    paths = [p for p in where if (p / "train").is_dir()]
    if not paths:
        raise FileNotFoundError(
            "사진 폴더가 없습니다. day07/common/data를 확인하거나 --root 경로를 지정하세요."
        )
    if len(paths) > 1:
        raise ValueError("후보가 여러 개입니다. --root로 사용할 data 한 곳을 고르세요.")
    return paths[0]


def loaders(root, batch, seed, flip, decode=False):
    # 사전학습 모델이 사용한 RGB 순서의 채널별 평균과 표준편차로 정규화합니다.
    norm = T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    resize, crop = T.Resize(256), T.CenterCrop(224)
    train_tf = T.Compose(
        [resize, crop]
        + ([T.RandomHorizontalFlip(0.5)] if flip else [])
        + [T.ToTensor(), norm]
    )
    # 검증과 시험은 무작위 좌우 반전을 빼서 모델을 복원할 때 같은 입력을 얻습니다.
    eval_tf = T.Compose([resize, crop, T.ToTensor(), norm])
    sets = []
    seen = {}
    h = hashlib.sha256()
    for split in ("train", "valid", "test"):
        folder = root / split
        if not folder.is_dir():
            raise FileNotFoundError(
                f"{folder} 폴더가 없습니다. --root는 train, valid, test가 함께 든 상위 폴더입니다."
            )
        try:
            ds = ImageFolder(folder, train_tf if split == "train" else eval_tf)
        except FileNotFoundError as exc:
            raise ValueError(f"{split}의 모든 클래스 폴더에 지원하는 사진을 한 장 이상 넣으세요.") from exc
        if len(ds.classes) < 2 or (sets and ds.class_to_idx != sets[0].class_to_idx):
            raise ValueError(
                f"{split}의 클래스 목록을 확인하세요. 세 집합에 같은 이름이 2종 이상 필요합니다."
            )
        for path, y in ds.samples:
            rel = Path(path).relative_to(root).as_posix()
            code = digest(path)
            if code in seen:
                raise ValueError(f"내용이 같은 파일이 있습니다. {seen[code]} / {rel}")
            seen[code] = rel
            try:
                with Image.open(path) as pic:
                    pic.verify()
                # JPEG는 헤더가 정상이어도 파일 뒷부분이 손상되었을 수 있습니다.
                # 전체 해독은 학습 전 check 명령에서만 수행합니다.
                if decode:
                    with Image.open(path) as pic:
                        pic.load()
            except (OSError, ValueError, SyntaxError) as exc:
                raise ValueError(f"이미지를 끝까지 읽을 수 없습니다. 원본 파일을 확인하세요. {rel}") from exc
            h.update(f"{rel}|{y}|{code}\n".encode())
        sets.append(ds)
        print(split, len(ds), "장")
    from data_check import verify
    verify(root, h.hexdigest(), seen)
    print("정답 순서", sets[0].class_to_idx, "자료 식별값", h.hexdigest()[:12])
    return [
        DataLoader(
            ds,
            batch_size=batch,
            shuffle=(j == 0),
            num_workers=0,
            generator=torch.Generator().manual_seed(seed + j),
        )
        for j, ds in enumerate(sets)
    ], h.hexdigest()


@torch.no_grad()
def evaluate(net, loader, device):
    # eval은 BN과 Dropout을 평가 모드로 전환합니다. @torch.no_grad()는 기울기 기록을 멈춥니다.
    net.eval()
    rows = []
    targets = []
    for x, y in loader:
        rows.append(net(x.to(device)).cpu())
        targets.append(y)
    z, y = torch.cat(rows), torch.cat(targets)
    if not torch.isfinite(z).all():
        raise ValueError("NaN 또는 무한 점수 발견")
    pred = z.argmax(1)
    return (
        dict(
            loss=torch.nn.functional.cross_entropy(z, y).item(),
            acc=(pred == y).double().mean().item(),
            f1=float(
                f1_score(y.numpy(), pred.numpy(), average="macro", zero_division=0)
            ),
        ),
        z,
        y,
    )


def chart(rows, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.9), layout="constrained")
    for j, (keys, title) in enumerate(
        [
            (("train_acc", "acc"), "Accuracy (%)"),
            (("train_loss", "loss"), "Cross-entropy"),
        ]
    ):
        for k, label, c in zip(
            keys, ["Train (during updates)", "Validation"], ["#205792", "#c35222"]
        ):
            valid = [r for r in rows if r[k] is not None]
            ax[j].plot(
                [r["epoch"] for r in valid],
                [r[k] * (100 if j == 0 else 1) for r in valid],
                label=label,
                marker="o",
                lw=2,
                c=c,
            )
        ax[j].set_title(title)
        ax[j].set_xlabel("Epoch")
        ax[j].grid(alpha=0.2)
        ax[j].legend(fontsize=8)
        ax[j].axvline(
            min(rows[1:], key=lambda x: x["loss"])["epoch"], color="#14796d", ls="--"
        )
    fig.savefig(path, dpi=140)
    plt.close(fig)
