"""Day08 Basic의 LSTM으로 다음 날 전력 소비량을 예측하는 로컬 API."""
import datetime as dt
import hashlib
import io
import math
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import torch
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator
from torch import nn

N = 28
# Day08 Basic의 weights/scores.json에 기록된 가중치 파일의 SHA-256.
SHA256 = "07bc0b70dafc87aed3a6a3adf5680f25d22532336e2cc96e69f3dcc5dcea7591"


class Day(BaseModel):
    model_config = ConfigDict(extra="forbid")
    date: dt.date
    gwh: float = Field(strict=True, gt=0, le=100_000, allow_inf_nan=False)


class PowerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task: Literal["power"]
    days: list[Day] = Field(min_length=N, max_length=N)

    @model_validator(mode="after")
    def validate_dates(self):
        # 날짜 차이로 비교하면 월말이나 윤일에도 연속된 하루를 판별할 수 있다.
        for a, b in zip(self.days, self.days[1:]):
            if b.date - a.date != dt.timedelta(days=1):
                raise ValueError("오래된 날부터 연속된 28일을 입력하세요.")
        if self.days[-1].date == dt.date.max:
            raise ValueError("다음 날짜를 계산할 수 없습니다.")
        return self


class Forecast(nn.Module):
    def __init__(self, width: int):
        super().__init__()
        # 저장된 파라미터의 키와 모양은 학습 때의 모듈 이름과 크기로 결정된다.
        self.body = nn.LSTM(3, width, batch_first=True)
        self.head = nn.Linear(width, 1)

    def forward(self, x):
        hidden, _ = self.body(x)
        return self.head(hidden[:, -1, :]).squeeze(-1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 시작할 때 한 번만 읽고, 해시를 확인한 바이트에서 CPU 모델을 복원한다.
    data = Path(__file__).with_name("lstm.pt").read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise RuntimeError("제공한 lstm.pt 파일의 SHA-256이 일치하지 않습니다.")
    ck = torch.load(io.BytesIO(data), weights_only=True, map_location="cpu")
    model = Forecast(ck["width"])
    model.load_state_dict(ck["state"], strict=True)
    app.state.model = model.eval()
    app.state.mean, app.state.std = ck["mean"], ck["std"]
    yield


app = FastAPI(title="Day09 · 전력 예측 실습", lifespan=lifespan)


@app.get("/ai-core/health")
def health():
    return {"ready": True}


@app.get("/ai-core/model-info")
def model_info():
    return {"power": {"model": "lstm", "window": N, "horizon": 1, "unit": "GWh"}}


@app.post("/ai-core/predict")
def predict(req: PowerRequest):
    # 입력 특성 세 개는 학습 통계로 표준화한 전력량과 요일의 sin, cos 값이다.
    mean, std = app.state.mean, app.state.std
    phase = torch.tensor([2 * math.pi * d.date.weekday() / 7 for d in req.days])
    power = torch.tensor([d.gwh for d in req.days], dtype=torch.float32)
    features = torch.stack([(power - mean) / std, phase.sin(), phase.cos()], dim=-1)
    with torch.inference_mode():
        # [28, 3] → [1, 28, 3]. 모델 출력을 학습 때의 표준편차와 평균으로 GWh 단위로 되돌린다.
        value = app.state.model(features.unsqueeze(0)).item() * std + mean
    if not math.isfinite(value):
        raise HTTPException(500, "예측값이 유한하지 않습니다.")
    tomorrow = req.days[-1].date + dt.timedelta(days=1)
    return {"task": "power", "model": "lstm", "date": tomorrow.isoformat(),
            "value": round(value, 3), "unit": "GWh"}
