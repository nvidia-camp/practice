# 6교시 · 표·사진·전력 모델 복원 및 예측  |  강사 · Advanced
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentor/03_Advanced"
# 6교시 시연 전 ai_core.py에서 해당 교시 해설과 구현을 확인하세요.
# 기본 실습은 5교시 run4/test.json까지 만든 뒤 진행합니다. 다른 학습 폴더라면 .env의 POWER_DIR을 맞추세요.
# python assets.py
# python ai_core.py
# python test_work.py 6
# 기본 표·사진 모델은 Day08/models에서 읽습니다. 개인 모델로 바꾸려면 connect_project.py와 connect_cnn.py를 보세요.

"""모델 3종을 등록하고 요청마다 같은 invoke를 사용합니다."""
from lab import Need

import base64, binascii, datetime as dt, importlib, io, json, os
from pathlib import Path
from typing import Literal, Annotated
from residual_models import project_table, build_cnn
from PIL import Image, UnidentifiedImageError
import torch
from torchvision import transforms as T
from torchvision.models import resnet18
from pydantic import BaseModel, Field, ConfigDict, model_validator
from sequence import ROOT, KINDS, N, features, restore, read_series

from assets import bundle, check_contract, power_choice, read_obj, DEFAULT_POWER as WEIGHTS
Number = Annotated[float, Field(strict=True, allow_inf_nan=False, ge=-1e10, le=1e10)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Table(Strict):
    task: Literal["table"]
    values: dict[str, Number]


class Picture(Strict):
    task: Literal["image"]
    image_b64: str = Field(min_length=4, max_length=4000000)


class Point(Strict):
    date: dt.date
    gwh: Annotated[float, Field(strict=True, gt=0, le=100000, allow_inf_nan=False)]


class Power(Strict):
    task: Literal["power"]
    days: list[Point] = Field(min_length=N, max_length=N)

    @model_validator(mode="after")
    def check_days(self):
        for a,b in zip(self.days, self.days[1:]):
            if (b.date-a.date).days != 1:
                raise ValueError("오래된 날짜부터 하루 간격으로 28일을 입력하세요.")
        if self.days[-1].date == dt.date.max:
            raise ValueError("다음 날짜를 계산할 수 없습니다.")
        return self


Request = Annotated[Table | Picture | Power, Field(discriminator="task")]


def load(path):
    # 수업에서 직접 만든 파일과 출처를 확인한 가중치만 엽니다.
    return torch.load(path, map_location="cpu", weights_only=True)


def previous(level):
    name = level.lower()
    if name not in ("basic","intermediate","advanced"):
        raise ValueError("지원하지 않는 난이도")
    return importlib.import_module("previous_"+name)


def table_model(ck):
    net = previous(ck["level"]).Model(len(ck["columns"]), len(ck["classes"]), ck["config"]["drop"])
    net.load_state_dict(ck["state"], strict=True)
    return net.eval()


def image_model(ck):
    cfg = ck["config"]
    k = len(cfg["classes"])
    if cfg["transform"] != "RGB / Resize 256 / CenterCrop 224 / ImageNet":
        raise ValueError("Day 07 평가 변환과 다릅니다.")
    if ck["mode"] == "project":
        if ck.get("architecture") != "MyCNN_v4" or ck.get("blocks") != 2:
            raise ValueError("12/29 MyCNN_v4의 잔차 블록 2개를 확인하세요.")
        net = build_cnn(k, ck["width"])
    elif ck["mode"] == cfg["level"].lower():
        net = previous(cfg["level"]).build(k)
    elif ck["mode"] in ("head","last","two","all"):
        # 해설 20261230-A-06-02 · 전이학습 모델의 출력층 복원하기 [필수]
        # head, last, two, all은 ResNet18 계열입니다. 외부 가중치 다운로드 없이 빈 구조 net을 만드세요.
        # 기존 fc의 입력 폭은 유지하고 출력 수를 k로 바꿉니다. 기본 CNN으로 실행되더라도 이 분기는 교시 점검에서 검사합니다.
        # 전체 모델의 state가 이미 있으므로 weights=None으로 구조만 만듭니다. 출력층을 바꾼 뒤 저장한 state를 읽어야 분류 클래스 수가 맞습니다.
        # BEGIN 20261230-A-06-02
        net = resnet18(weights=None)
        net.fc = torch.nn.Linear(net.fc.in_features, k)
        # END 20261230-A-06-02
    else:
        raise ValueError("알 수 없는 CNN 구조")
    net.load_state_dict(ck["state"], strict=True)
    return net.eval()


def image_tensor(text):
    try:
        raw = base64.b64decode(text, validate=True)
        with Image.open(io.BytesIO(raw), formats=["JPEG","PNG"]) as im:
            if im.width*im.height > 12000000:
                raise ValueError("1200만 픽셀 이하의 사진을 사용하세요.")
            rgb = im.convert("RGB")
    except (OSError, ValueError, Image.DecompressionBombError, binascii.Error, UnidentifiedImageError) as exc:
        raise ValueError("JPEG 또는 PNG의 Base64와 크기를 확인하세요.") from exc
    transform = T.Compose([T.Resize(256), T.CenterCrop(224), T.ToTensor(),
                           T.Normalize([.485,.456,.406],[.229,.224,.225])])
    return transform(rgb).unsqueeze(0)


def device_for(task):
    name = (os.getenv(task.upper() + "_DEVICE") or "cpu").strip().lower()
    if name not in ("cpu", "cuda") or (name == "cuda" and not torch.cuda.is_available()):
        raise ValueError(f"{task} 장치를 확인하세요. GPU가 없으면 --device cpu로 연결하세요.")
    if name == "cuda":
        torch.backends.cudnn.allow_tf32 = False
        torch.backends.cuda.matmul.allow_tf32 = False
    return torch.device(name)


def describe(net, architecture, device, width=None, blocks=None):
    return dict(architecture=architecture, device=str(device), width=width, blocks=blocks,
                params=sum(p.numel() for p in net.parameters()))


def classify(task, name, labels, logits):
    p, idx = logits.softmax(dim=1).max(dim=1)
    return dict(task=task, model=name, label=str(labels[idx.item()]), score=round(p.item(),6))


class Core:
    def __init__(self, kind=None, folder=None, table_path=None, image_path=None):
        # 모델 경로를 바꿔도 입력 검증과 응답 형식은 그대로 유지합니다.
        tp, _, tm = bundle("table", table_path)
        ip, _, im = bundle("image", image_path)
        self.t, self.i = load(tp), load(ip)
        check_contract(self.t, self.i, tm, im)
        self.image_reference = im["sample"]
        self.table_sha = tm["files"]["frozen.pt"]
        self.image_sha = im["files"]["best.pt"]
        # 인수 → 환경 변수 → 내 run4 또는 배포본 순으로 해석합니다.
        power_home, kind = power_choice(kind, folder)
        # 해설 20261230-A-06-01 · 체크포인트 경로 결정하기 [필수]
        # power_choice가 고른 Path 객체 power_home과 모델 이름 kind를 사용하세요.
        # 검사된 kind 이름에 .pt를 붙여 Path로 결합하고 제공된 load 함수로 읽어 self.p에 저장하세요.
        # 명시적으로 전달한 경로를 우선하면 동료의 한 파일만 별도로 검증할 수 있습니다. load는 CPU와 weights_only 모드를 사용합니다.
        # 파일명과 내부 kind를 다음 줄에서 다시 확인합니다.
        # BEGIN 20261230-A-06-01
        self.p = load(power_home / (kind + ".pt"))
        # END 20261230-A-06-01
        if self.p["kind"] != kind:
            raise ValueError("요청한 모델과 파일 내부의 이름이 다릅니다.")
        # 입력 파일에 저장된 level로 복원하므로 다른 난이도의 완성본도 읽을 수 있습니다.
        self.table_kind = (os.getenv("TABLE_MODEL") or "project").lower()
        if self.table_kind == "selected":
            self.table_kind = self.t["selected"].lower()
        if self.table_kind not in ("ml", "dnn", "project"):
            raise ValueError("TABLE_MODEL은 project, ml, dnn, selected 중 하나입니다.")
        self.table_device = device_for("table") if self.table_kind == "project" else torch.device("cpu")
        self.image_device = device_for("image")
        self.tab = (project_table(self.t) if self.table_kind == "project" else table_model(self.t)).to(self.table_device)
        self.cnn = image_model(self.i).to(self.image_device)
        self.seq = restore(self.p)

    def info(self):
        own = self.t["project"] if self.table_kind == "project" else {}
        tab = describe(self.tab, "MyNet_B" if own else "DNN", self.table_device, own.get("width"), own.get("blocks"))
        if self.table_kind == "ml":
            tab.update(architecture="LogisticRegression", params=self.t["ml_w"].numel()+self.t["ml_b"].numel())
        arch = self.i.get("architecture") or ("ResNet18" if self.i["mode"] in ("head","last","two","all") else "CNN")
        photo = describe(self.cnn, arch, self.image_device, self.i.get("width"), self.i.get("blocks"))
        return dict(table=dict(columns=self.t["columns"], classes=self.t["classes"], sha256=self.table_sha, **tab,
                               model=self.table_kind, level=self.t["level"]),
                    image=dict(model=self.i["mode"], classes=self.i["config"]["classes"], sha256=self.image_sha, **photo,
                               level=self.i["config"]["level"], transform=self.i["config"]["transform"]),
                    power=dict(model=self.p["kind"], window=N, horizon=1, unit="GWh"))

    @torch.inference_mode()
    def invoke(self, req: Request):
        if isinstance(req, Table):
            ck = self.t
            if set(req.values) != set(ck["columns"]):
                raise ValueError("필수 열과 추가 열을 model-info에서 대조하세요.")
            # 해설 20261230-A-06-03 · 표의 특성 순서 복구하기 [필수]
            # req.values는 열 이름과 숫자의 사전입니다. ck의 columns 순서대로 값을 읽어 float32 텐서 x를 만드세요.
            # 한 행이어도 배치 축을 유지하세요. 기본 Dry Bean 자료는 [1, 16]이며 요청 키를 뒤집어도 결과가 같아야 합니다.
            # 사전의 도착 순서는 훈련 순서를 보장하지 않습니다. 안쪽 목록은 열, 바깥쪽 목록은 표본입니다.
            # 누락과 추가 열은 재배열 전에 검사해야 다른 값으로 조용히 대체되지 않습니다.
            # BEGIN 20261230-A-06-03
            x = torch.tensor([[req.values[k] for k in ck["columns"]]], dtype=torch.float32)
            # END 20261230-A-06-03
            if self.table_kind == "ml":
                return logistic(ck, x)
            if self.table_kind == "project":
                # 잔차망 B는 첫 DNN의 raw/scaled 선정과 무관하게 훈련 통계로 표준화했습니다.
                x = ((x.double() - ck["mean"]) / ck["std"]).float().to(self.table_device)
                return classify("table", "project", ck["classes"], self.tab(x))
            if ck["config"]["scaled"]:
                x = (x-ck["mean"].float()) / ck["std"].float()
            return classify("table","dnn",ck["classes"],self.tab(x))
        if isinstance(req, Picture):
            # 사진을 표준화한 뒤 첫 합성곱이 있는 장치로 보냅니다.
            def prepare_photo(text):
                return image_tensor(text).to(self.image_device)
            logits = self.cnn(prepare_photo(req.image_b64))
            return classify("image",self.i["mode"],self.i["config"]["classes"],logits)
        if not isinstance(req, Power):
            raise ValueError("지원하지 않는 요청입니다.")
        ck = self.p
        dates = [d.date for d in req.days]
        # 해설 20261230-A-06-04 · 훈련 때의 특성 재사용하기 [필수]
        # dates와 같은 순서로 req.days에서 gwh 목록을 뽑으세요. 체크포인트 평균과 표준편차로 features를 호출해 x를 만드세요.
        # 결과는 [28, 3]입니다. 요청 28일에서 새로운 평균을 계산하면 안 됩니다.
        # 표준화와 요일 순서가 달라지면 모양이 맞더라도 의미가 바뀝니다. 학습 코드의 함수를 공유해 변환 규칙을 고정합니다.
        # BEGIN 20261230-A-06-04
        x = features(dates, [d.gwh for d in req.days], ck["mean"], ck["std"])
        # END 20261230-A-06-04
        # 해설 20261230-A-06-05 · 예측을 GWh로 되돌리기 [필수]
        # x의 맨 앞에 배치 축을 더한 뒤 self.seq에 넘기세요. 단일 예측을 Python 숫자 z로 꺼내세요.
        # 훈련 표준편차와 평균으로 표준화를 역변환해 result에 담습니다. 반올림은 아래 응답 조립 단계에 맡기세요.
        # 모델 입력은 [1, 28, 3]이고 출력은 [1]입니다. item으로 값을 꺼낸 다음 표준편차를 곱하고 평균을 더해야 GWh가 됩니다.
        # 동일한 날짜를 넣어도 모델이 다르면 예측값은 달라질 수 있습니다.
        # BEGIN 20261230-A-06-05
        z = self.seq(x.unsqueeze(0)).item()
        result = z * ck["std"] + ck["mean"]
        # END 20261230-A-06-05
        if not __import__("math").isfinite(result):
            raise ValueError("모델의 출력이 유한한지 확인하세요.")
        return dict(task="power", model=ck["kind"], date=(dates[-1]+dt.timedelta(days=1)).isoformat(),
                    value=round(result,3), unit=ck["unit"])


def logistic(ck, x):
    # 28일 기준 모델은 항상 훈련 표준화를 적용한 뒤 결정 점수를 계산합니다.
    z = (x-ck["mean"]) / ck["std"]
    scores = z.to(ck["ml_w"]) @ ck["ml_w"].T + ck["ml_b"]
    if scores.shape[1] == 1:
        # 이진 분류의 단일 logit을 [0, logit]으로 바꾸면 softmax가 sigmoid와 같습니다.
        scores = torch.cat([torch.zeros_like(scores), scores], dim=1)
    labels = [ck["classes"][i] for i in ck["ml_class"]]
    return classify("table", "ml", labels, scores)


def samples():
    dates, data = read_series()
    stop = dates.index(dt.date(2015,1,1))
    return [Table(task="table", values=read_obj(bundle("table")[1])),
            Picture(task="image", image_b64=base64.b64encode(bundle("image")[1].read_bytes()).decode()),
            Power(task="power", days=[Point(date=dates[j],gwh=float(data[j])) for j in range(stop-N,stop)])]


if __name__ == "__main__":
    from lab import require, save_result
    require(6)
    torch.set_num_threads(2)
    engine = Core()
    results = [engine.invoke(req) for req in samples()]
    # 이 점검은 한 장의 통신 결과입니다. 전체 시험 정확도와 구분합니다.
    ref = engine.image_reference
    if results[1]["label"] != ref["label"] or abs(results[1]["score"] - ref["score"]) > 1e-4:
        raise ValueError("12/29 통신용 사진의 예측을 재현하지 못했습니다.")
    for result in results:
        print(result)
    save_result("predictions", results)
    save_result("model_info", engine.info())
