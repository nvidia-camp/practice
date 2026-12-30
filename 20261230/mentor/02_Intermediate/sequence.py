# 1~5교시 · 28일 표본에서 다음 날 전력 예측까지  |  강사 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentor/02_Intermediate"
# 아래에서 지금 진행하는 교시만 실행하세요. 1~2교시는 inspect_step.py가 sequence.py를 불러옵니다.
# [1교시] 28일 입력과 다음 날 정답  |  sequence.py
# python inspect_step.py lstm
# 첫 검증 정답 날짜 2015-01-01을 확인하세요. 뒤 교시의 미완성 연산은 건너뛸 수 있습니다.
# python test_work.py 1
# [2교시] RNN의 마지막 상태  |  sequence.py · inspect_step.py
# python inspect_step.py rnn
# python test_work.py 2
# [3교시] RNN·LSTM 비교  |  sequence.py
# python inspect_step.py lstm
# python sequence.py --models rnn lstm --out run3
# python test_work.py 3
# [4교시] Transformer 포함 세 모델 비교  |  sequence.py
# python inspect_step.py transformer
# python sequence.py --out run4
# python test_work.py 4
# [5교시] 검증 MAE로 고른 이유를 기록한 뒤 최종 시험 한 번  |  sequence.py
# run4/scores.json의 winner를 확인하세요. run4/test.json이 이미 있다면 --final은 건너뛰세요.
# python sequence.py --out run4 --final
# python test_work.py 5
# 학습은 교시별로 한 번만 진행하세요. 다시 학습할 때는 새 폴더명을 학습·검사·최종 평가의 --out에 똑같이 씁니다.
# 예를 들어 run4_new를 썼다면 이후 .env의 POWER_DIR=run4_new와 8교시 --source, --run도 맞추세요.

"""Day 08 · 모델 구조, 학습, 검증, 복원. python sequence.py --device cuda"""
from lab import Need

from pathlib import Path
import os, hashlib
import argparse, copy, csv, datetime as dt, json, math, time
import torch
from torch import nn

ROOT = Path(__file__).resolve().parent
N = 28
KINDS = ("rnn", "lstm", "transformer")
FEATURES = ["gwh_z", "weekday_sin", "weekday_cos"]


def read_series():
    with (ROOT / "power.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    dates = [dt.date.fromisoformat(r["date"]) for r in rows]
    values = [float(r["gwh"]) for r in rows]
    if len(dates) != 4383 or dates[0] != dt.date(2006,1,1) or dates[-1] != dt.date(2017,12,31):
        raise ValueError("공통 전력 자료 2006~2017년 4,383일을 확인하세요.")
    if not all((b-a).days == 1 for a,b in zip(dates, dates[1:])):
        raise ValueError("날짜 누락, 중복 또는 정렬 오류")
    if not all(math.isfinite(v) and v > 0 for v in values):
        raise ValueError("일별 소비량을 확인하세요.")
    return dates, torch.tensor(values, dtype=torch.float32)


def features(dates, values, mean, std):
    # 월요일=0, 일요일=6. 일요일과 월요일도 가까워지도록 원 위에 놓습니다.
    phase = torch.tensor([2*math.pi*d.weekday()/7 for d in dates])
    # 해설 20261230-I-01-01 · 훈련 통계로 소비량 표준화하기 [필수]
    # values는 GWh 목록 또는 텐서입니다. float32로 변환하고 전달받은 평균을 뺀 뒤 표준편차로 나누세요.
    # 결과 z의 길이는 날짜 수와 같습니다. 현재 창이나 검증 자료로 통계를 다시 계산하지 마세요.
    # as_tensor는 목록과 텐서를 모두 받습니다. mean과 std는 2014년까지의 자료로 정한 값입니다.
    # 훈련과 추론이 이 함수를 공유하므로 같은 소비량의 표준화 점수도 동일합니다.
    # BEGIN 20261230-I-01-01
    z = (torch.as_tensor(values, dtype=torch.float32)-mean) / std
    # END 20261230-I-01-01
    # 해설 20261230-I-01-02 · 하루 세 특성 묶기 [필수]
    # z와 라디안 phase가 준비된 상태입니다. 표준화 소비량, 요일 사인, 요일 코사인 순서로 새 축을 만드세요.
    # [날짜 수, 3] 텐서를 반환합니다. 7일 간격인 두 행에서 뒤 두 열이 같은지 확인하세요.
    # stack의 dim=-1은 길이가 같은 세 벡터를 마지막 축에 나란히 놓습니다.
    # 세 특성의 순서도 모델이 학습한 정보입니다. 순서가 바뀌어도 모양은 같으니 값을 확인합니다.
    # BEGIN 20261230-I-01-02
    return torch.stack([z, phase.sin(), phase.cos()], dim=-1)
    # END 20261230-I-01-02


def windows(x, values):
    # i번 표본은 i부터 i+27까지와 i+28의 정답입니다. 끝의 미완성 창은 제외합니다.
    # 해설 20261230-I-01-03 · 과거 28일의 입력 창 만들기 [필수]
    # x의 한 행은 하루치 특성 3개입니다. t를 N부터 관측 수 직전까지 한 칸씩 옮기세요.
    # 각 t 직전 N행만 잘라 표본 축으로 쌓아 X에 저장합니다. 정답 날짜 t는 창에서 제외합니다.
    # 전체 자료에서 [4355, 28, 3]인지, 첫 창이 1월 1~28일인지 확인하세요.
    # 슬라이스의 끝은 포함하지 않습니다. t=N일 때 0번부터 27번까지 사용합니다.
    # 각 창을 새 0번 축으로 쌓으면 미니배치에서 표본 번호만 섞을 수 있습니다.
    # BEGIN 20261230-I-01-03
    X = torch.stack([x[t-N:t] for t in range(N, len(values))])
    # END 20261230-I-01-03
    y = values[N:]
    return X, y


class Forecast(nn.Module):
    def __init__(self, kind, width=32):
        super().__init__()
        self.kind = kind
        if kind == "rnn":
            # 해설 20261230-I-02-01 · RNN의 입력 차원 지정하기 [필수]
            # 하루 특성 수는 3개, 상태 차원은 인자 width입니다. 단방향 기본 RNN을 생성해 self.body에 담으세요.
            # 입력 축은 [표본, 시간, 특성]입니다. 16개 표본을 넣어 [16, 28, 32]가 나오는지 확인하세요.
            # 첫 인자는 시간 길이가 아니라 한 시점의 특성 수입니다. batch_first=True로 입력과 시점별 출력의 선두에 배치 축을 둡니다.
            # 기본 1층 단방향 RNN의 최종 상태는 여전히 [1, B, H]입니다.
            # BEGIN 20261230-I-02-01
            self.body = nn.RNN(3, width, batch_first=True)
            # END 20261230-I-02-01
        elif kind == "lstm":
            # 해설 20261230-I-03-01 · LSTM 생성하기 [필수]
            # RNN과 같은 일별 입력 크기와 은닉 차원을 갖는 LSTM을 self.body에 지정하세요.
            # 배치 축을 맨 앞에 두세요. 은닉상태와 셀 상태가 각각 [1, B, 32]인지 확인하세요.
            # nn.LSTM은 입력·망각·기억 후보·출력의 선형 변환을 한 번에 계산합니다.
            # 순환층 파라미터는 4×32×(3+32+2)개이고 회귀층 33개를 더하면 4,769개입니다.
            # BEGIN 20261230-I-03-01
            self.body = nn.LSTM(3, width, batch_first=True)
            # END 20261230-I-03-01
        elif kind == "transformer":
            # 해설 20261230-I-04-01 · 입력 투영층 만들기 [필수]
            # 날짜별 특성 3개를 width차원으로 바꾸는 선형층을 self.proj에 지정하세요.
            # [B, 28, 3]에서 앞 두 축은 그대로 두고 마지막 축만 바꿉니다.
            # nn.Linear는 마지막 축에 같은 선형 변환을 적용합니다. 시간별로 28개 층을 만들 필요가 없습니다.
            # BEGIN 20261230-I-04-01
            self.proj = nn.Linear(3, width)
            # END 20261230-I-04-01
            # 해설 20261230-I-04-02 · 학습할 위치 벡터 등록하기 [필수]
            # 평균 0, 표준편차 1인 난수로 [1, N, width]를 만든 뒤 크기를 0.02배로 줄이세요.
            # 학습 가능한 파라미터로 등록해 self.pos에 둡니다. 배치마다 같은 위치 벡터를 사용합니다.
            # 맨 앞 1은 모든 표본에 브로드캐스트됩니다. nn.Parameter로 등록해야 optimizer와 state_dict에 포함됩니다.
            # 학습값은 28×32=896개입니다. 요일 정보와 달리 창 안에서의 순서를 표현합니다.
            # BEGIN 20261230-I-04-02
            self.pos = nn.Parameter(torch.randn(1, N, width)*0.02)
            # END 20261230-I-04-02
            # 해설 20261230-I-04-03 · 단일 인코더 층 구성하기 [필수]
            # 모델 폭 width에 헤드 4개, FFN 중간 폭 64, 드롭아웃 0.1인 인코더 층 하나를 self.body에 지정하세요.
            # 배치 축을 앞에 둡니다. 헤드 하나당 8차원이고 출력은 [B, 28, 32]여야 합니다.
            # TransformerEncoderLayer는 어텐션과 FFN, 잔차 연결과 정규화를 포함합니다. 32를 4로 나누어 헤드 차원을 얻습니다.
            # 예측할 다음 날은 입력 창에 없으므로 28일을 모두 참조합니다.
            # BEGIN 20261230-I-04-03
            self.body = nn.TransformerEncoderLayer(
                width, nhead=4, dim_feedforward=64, dropout=0.1, batch_first=True)
            # END 20261230-I-04-03
        else:
            raise ValueError(kind)
        self.head = nn.Linear(width, 1)

    def forward(self, x):
        # 모든 위치가 관측된 과거입니다. 마지막 위치에서 다음 하루만 예측합니다.
        if self.kind == "transformer":
            h = self.body(self.proj(x) + self.pos)
        else:
            h, _ = self.body(x)
        return self.head(h[:, -1, :]).squeeze(-1)


def restore(ck):
    if (not math.isfinite(ck["mean"]) or not math.isfinite(ck["std"])
            or ck["features"] != FEATURES or ck["window"] != N
            or ck["unit"] != "GWh" or ck["std"] <= 0):
        raise ValueError("전처리 계약이 다릅니다.")
    model = Forecast(ck["kind"], ck["width"])
    model.load_state_dict(ck["state"], strict=True)
    model.eval()
    return model


def metrics(pred, truth):
    error = pred - truth
    return {"mae": error.abs().mean().item(), "rmse": error.square().mean().sqrt().item()}


def fit(kind, x, y, a, b, mean, std, device, epochs, out):
    torch.manual_seed(42)
    gen = torch.Generator().manual_seed(42)
    model = Forecast(kind).to(device)
    # 학습을 시작하기 전에 같은 난이도의 관찰 코드로 내부 계산을 대조합니다.
    from inspect_step import probe
    probe(kind, model, x[:16])
    opt = torch.optim.Adam(model.parameters(), lr=0.003)
    history, best = [], float("inf")
    if device == "cuda":
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    for epoch in range(1, epochs+1):
        model.train()
        total = torch.zeros((), device=device)
        for ids in torch.randperm(a, generator=gen).split(128):
            # 섞는 것은 완성된 훈련 표본의 순서입니다. 창 안의 날짜는 유지합니다.
            # 해설 20261230-I-03-02 · 이전 배치 기울기 비우기 [필수]
            # 새 미니배치에서 opt가 관리하는 기울기를 초기화하세요. 기울기 버퍼를 None으로 되돌리는 옵션을 사용하세요.
            # 한 배치의 기울기만 다음 갱신에 쓰이도록 순전파 전에 처리합니다.
            # backward는 기존 grad에 더합니다. set_to_none=True로 불필요한 0 채우기를 줄이고 이번 배치의 기울기를 새로 만듭니다.
            # BEGIN 20261230-I-03-02
            opt.zero_grad(set_to_none=True)
            # END 20261230-I-03-02
            pred_z = model(x[ids])
            # 해설 20261230-I-03-03 · 같은 단위로 손실 계산하기 [필수]
            # pred_z는 현재 배치의 표준화 예측입니다. 같은 ids의 y를 뽑아 훈련 평균과 표준편차로 변환하세요.
            # 두 벡터의 평균 절대 오차를 역전파 가능한 스칼라 텐서 loss에 담으세요. 파이썬 숫자로 변환하지 마세요.
            # y는 GWh, pred_z는 표준화 점수입니다. 기준을 맞춘 뒤 l1_loss의 기본 평균을 사용합니다.
            # 화면에는 훈련 평균 손실에 표준편차를 곱해 GWh로 복원합니다.
            # BEGIN 20261230-I-03-03
            loss = nn.functional.l1_loss(pred_z, (y[ids]-mean)/std)
            # END 20261230-I-03-03
            # 해설 20261230-I-03-04 · 기울기 계산과 갱신 순서 잡기 [필수]
            # 스칼라 loss에서 기울기를 구하세요. 모델 전체의 기울기 노름 상한을 1.0으로 제한한 뒤 opt로 한 번 갱신하세요.
            # 세 동작의 순서를 지키고 손실이 유한한지 확인하세요.
            # backward가 각 파라미터의 grad를 만듭니다. clip_grad_norm_은 전체 노름이 클 때만 비례 축소합니다.
            # Adam은 step 시점의 기울기를 읽습니다. 갱신이 끝난 다음 제한하면 이번 배치에는 효과가 없습니다.
            # BEGIN 20261230-I-03-04
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            # END 20261230-I-03-04
            total += loss.detach()*len(ids)
        model.eval()
        with torch.inference_mode():
            pred = model(x[a:b])*std + mean
            score = metrics(pred, y[a:b])
        history.append(dict(epoch=epoch, train=total.item()/a*std, **score))
        if score["mae"] < best:
            best = score["mae"]
            ck = dict(kind=kind, epoch=epoch, width=32, window=N, features=FEATURES,
                      mean=mean, std=std, unit="GWh", state=copy.deepcopy(model.state_dict()),
                      validation=pred.cpu().clone())
    if device == "cuda":
        torch.cuda.synchronize()
    seconds = time.perf_counter()-start
    peak = torch.cuda.max_memory_allocated()/2**20 if device == "cuda" else None
    torch.save(ck, out / (kind+".pt"))
    return dict(kind=kind, history=history, epoch=ck["epoch"], seconds=seconds,
                params=sum(p.numel() for p in model.parameters()), peak=peak,
                predictions=ck["validation"].tolist(), **metrics(ck["validation"], y[a:b].cpu()))


def train(device, epochs, out, kinds=KINDS):
    if device not in ("cpu", "cuda"):
        raise SystemExit("DEVICE는 cpu, cuda 또는 빈 값으로 지정하세요.")
    if device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("CUDA를 확인하거나 --device cpu 로 실행하세요.")
    if epochs < 1:
        raise ValueError("epochs는 1 이상입니다.")
    if len(set(kinds)) != len(kinds):
        raise ValueError("동일한 모델을 두 번 선택할 수 없습니다.")
    if (out/"scores.json").exists() or (out/"test.json").exists():
        raise SystemExit("이미 결과가 있는 폴더입니다. 재학습은 --out run4_new처럼 새 이름을 사용하세요.")
    # 장치 간 복원 검사에서 빠른 근사 계산의 영향을 줄입니다.
    torch.set_float32_matmul_precision('highest')
    if device == 'cuda':
        torch.backends.cudnn.allow_tf32 = False
    ds, raw = read_series()
    from lab import require
    require(3 if "transformer" not in kinds else 4)
    v = ds.index(dt.date(2015,1,1))
    t = ds.index(dt.date(2017,1,1))
    # 평균과 표준편차는 훈련 기간에 한정합니다. 정답 날짜로 분할합니다.
    mean, std = raw[:v].mean().item(), raw[:v].std(unbiased=False).item()
    X, Y = windows(features(ds, raw, mean, std), raw)
    a,b = v-N, t-N
    x, y = X.to(device), Y.to(device)
    base = raw[v-7:t-7]
    report = dict(device=torch.cuda.get_device_name() if device=="cuda" else "CPU",
                  version=str(torch.__version__), sizes=[a,b-a,len(Y)-b],
                  valid=raw[v:t].tolist(), baseline=dict(predictions=base.tolist(),
                  **metrics(base, raw[v:t])), models=[])
    out.mkdir(exist_ok=True, parents=True)
    for name in kinds:
        item = fit(name, x, y, a, b, mean, std, device, epochs, out)
        print(name, "검증 MAE", item["mae"], "최적 회차", item["epoch"], flush=True)
        report["models"].append(item)
    winner = min(report["models"], key=lambda m:m["mae"])["kind"]
    ck = torch.load(out/(winner+".pt"), map_location="cpu", weights_only=True)
    net = restore(ck)
    with torch.inference_mode():
        reload_pred = net(X[a:b])*std + mean
        delta = (reload_pred-ck["validation"]).abs().max().item()
        torch.testing.assert_close(reload_pred, ck["validation"], rtol=1e-5, atol=0.01)
    # 서로 다른 실행의 파일을 섞지 않도록 비교표와 실제 가중치를 한 세트로 묶습니다.
    report.update(winner=winner, reload_max=delta, epochs=epochs, seed=42, batch=128,
                  data_sha256=hashlib.sha256((ROOT/"power.csv").read_bytes()).hexdigest(),
                  files={name+".pt": hashlib.sha256((out/(name+".pt")).read_bytes()).hexdigest() for name in kinds})
    (out/"scores.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),"utf8")
    print("검증 예측 복원 최대 차이", delta, "선정", winner, "저장", out)
    if set(kinds) == set(KINDS):
        print("선정 근거를 확인한 뒤 5교시에서 같은 폴더로 --final을 한 번 실행하세요.")
    else:
        print("모든 후보를 비교하려면 4교시에서 세 모델을 새 폴더에 학습하세요.")


@torch.inference_mode()
def final(out):
    from lab import require
    require(5)
    if (out/"test.json").exists():
        raise SystemExit("이미 시험한 실행입니다. 결과는 test.json에서 확인하세요.")
    report = json.loads((out/"scores.json").read_text("utf8"))
    rows = report["models"]
    if {row["kind"] for row in rows} != set(KINDS):
        raise SystemExit("4교시 세 모델을 모두 학습한 run4를 지정하세요.")
    winner = min(rows, key=lambda row: row["mae"])["kind"]
    if winner != report["winner"]:
        raise ValueError("검증 MAE로 선택한 모델과 저장된 모델이 다릅니다.")
    if hashlib.sha256((ROOT/"power.csv").read_bytes()).hexdigest() != report["data_sha256"]:
        raise ValueError("훈련 당시의 전력 자료와 다릅니다.")
    if hashlib.sha256((out/(winner+".pt")).read_bytes()).hexdigest() != report["files"][winner+".pt"]:
        raise ValueError("선택한 가중치의 SHA-256이 다릅니다.")
    val = next(row for row in rows if row["kind"] == winner)
    residuals = torch.tensor(report["valid"]) - torch.tensor(val["predictions"])
    # 해설 20261230-I-05-01 · 검증에서 가장 큰 오차 찾기 [필수]
    # residuals는 실제값에서 예측값을 뺀 731개 잔차입니다. 절댓값이 가장 큰 위치를 정수 worst에 저장하세요.
    # 0은 2015년 1월 1일입니다. 해당 날짜 잔차의 부호로 과소·과대 예측을 구분하세요.
    # argmax로 값이 아닌 위치를 구합니다. 부호가 큰 음수도 포함하려면 먼저 절댓값을 적용합니다.
    # 날짜 계산에는 Python 정수를 사용합니다.
    # BEGIN 20261230-I-05-01
    worst = int(residuals.abs().argmax())
    # END 20261230-I-05-01
    if not 0 <= worst < len(residuals) or residuals[worst].abs() != residuals.abs().max():
        raise ValueError("731개 검증 잔차 중 절댓값이 가장 큰 날을 다시 찾으세요.")
    worst_day = dt.date(2015, 1, 1) + dt.timedelta(days=worst)
    print("검증 최대 절대 오차의 날짜",worst_day,"잔차",round(float(residuals[worst]),3),"GWh")
    for row in rows:
        print(row["kind"],"검증 MAE",round(row["mae"],3),"피크 MiB",row["peak"],"시간",round(row["seconds"],3))
    ck = torch.load(out/(winner+".pt"), map_location="cpu", weights_only=True)
    net = restore(ck)
    dates, raw = read_series()
    v = dates.index(dt.date(2015,1,1))
    t = dates.index(dt.date(2017,1,1))
    X,Y = windows(features(dates,raw,ck["mean"],ck["std"]),raw)
    pred = net(X[v-N:t-N])*ck["std"] + ck["mean"]
    torch.testing.assert_close(pred,ck["validation"],rtol=1e-5,atol=.01)
    delta = (pred-ck["validation"]).abs().max().item()
    test = net(X[t-N:])*ck["std"] + ck["mean"]
    truth = Y[t-N:]
    # 해설 20261230-I-05-02 · 7일 전 같은 요일 기준선 만들기 [필수]
    # t는 2017년 첫날의 원본 위치입니다. 시험 기간의 각 날보다 정확히 7일 이른 소비량을 잘라 baseline에 저장하세요.
    # 길이는 365이고 첫 값은 2016년 12월 25일, 마지막 값은 2017년 12월 24일입니다.
    # 시작 위치와 끝 경계를 똑같이 7일씩 왼쪽으로 옮깁니다. 매일 전날까지 실제 관측이 들어오는 하루 앞 예측을 가정합니다.
    # BEGIN 20261230-I-05-02
    baseline = raw[t-7:-7]
    # END 20261230-I-05-02
    diff = test - truth
    # 해설 20261230-I-05-03 · 평균 절대 오차 계산하기 [필수]
    # diff는 예측값에서 실제값을 뺀 GWh 단위 텐서입니다. 부호를 없앤 후 전체 날짜 평균을 Python 숫자 mae에 담으세요.
    # 0 이상이며 큰 오차와 작은 오차가 서로 상쇄되지 않아야 합니다.
    # 절댓값을 먼저 취합니다. item()은 집계된 단일 값을 JSON으로 저장할 수 있는 숫자로 바꿉니다.
    # BEGIN 20261230-I-05-03
    mae = diff.abs().mean().item()
    # END 20261230-I-05-03
    # 해설 20261230-I-05-04 · 큰 오차에 민감한 지표 계산하기 [필수]
    # diff의 각 원소를 제곱하고 평균을 낸 다음 제곱근을 구하세요. Python 숫자 rmse로 저장하세요.
    # 단위는 GWh입니다. 같은 자료의 MAE보다 작아지지 않는지 확인하세요.
    # 제곱 평균에 마지막으로 제곱근을 적용해야 원래 단위로 돌아옵니다. 먼저 제곱근을 적용하면 MAE와 같아집니다.
    # BEGIN 20261230-I-05-04
    rmse = diff.square().mean().sqrt().item()
    # END 20261230-I-05-04
    measured = dict(mae=mae, rmse=rmse)
    # Python과 float32의 제곱근 계산에는 미세한 반올림 차이가 생깁니다.
    for key, reference in metrics(test, truth).items():
        if not math.isclose(measured[key], reference, rel_tol=1e-6, abs_tol=1e-5):
            raise ValueError(f"{key.upper()} 계산을 확인하세요. 시험 구간의 단위는 GWh입니다.")
    # 길이가 365여도 기준선의 시작일이 하루 어긋날 수 있어 날짜로 다시 찾습니다.
    by_date = dict(zip(dates, raw))
    reference = torch.stack([by_date[day - dt.timedelta(days=7)] for day in dates[t:]])
    if baseline.shape != truth.shape or not torch.equal(baseline, reference):
        raise ValueError("기준선은 각 시험일의 7일 전 실측값입니다. 2016-12-25부터 2017-12-24까지 확인하세요.")
    report.update(test=measured, test_baseline=metrics(baseline,truth))
    report["worst_day"] = worst_day.isoformat()
    report["residual"] = float(residuals[worst])
    report["gain_pct"] = 100*(1 - mae/report["test_baseline"]["mae"])
    expected_gain = 100 * (report["test_baseline"]["mae"] - mae) / report["test_baseline"]["mae"]
    if not math.isclose(report["gain_pct"], expected_gain, rel_tol=1e-6, abs_tol=1e-5):
        raise ValueError("기준선 MAE를 분모로 감소율(%)을 다시 계산하세요.")
    print("기준선 대비 MAE 감소율",round(report["gain_pct"],2),"%")
    (out/"test.json").write_text(json.dumps({k:report[k] for k in ("winner","test","test_baseline","worst_day","residual","gain_pct")},indent=2),"utf8")
    print("복원 최대 차이",delta, "선정",winner,"시험",report["test"], "기준선",report["test_baseline"])


def result_dir(option=None, hour=4):
    """CLI는 현재 위치, .env의 상대 경로는 난이도 폴더를 기준으로 읽습니다."""
    if option is not None:
        return Path(option).expanduser().resolve()
    if hour == 3:
        return ROOT / "run3"
    value = os.getenv("POWER_DIR", "").strip()
    return (ROOT / Path(value or "run4").expanduser()).resolve()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--device", choices=["cuda","cpu"], default=os.environ.get("DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu"))
    p.add_argument("--out", type=Path, help="학습 결과 폴더. 최종 평가에는 학습 때와 같은 폴더를 지정하세요.")
    p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--models", nargs="+", choices=KINDS, default=KINDS)
    p.add_argument("--final", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(2)
    # 학습을 다시 할 때 기존 추론 폴더를 덮지 않도록 POWER_DIR는 읽기에만 씁니다.
    args.out = result_dir(args.out) if args.final else (args.out or ROOT / "run4")
    if args.out.resolve() == (ROOT/"weights").resolve():
        raise SystemExit("제공된 weights 폴더를 보존하세요. --out run4를 사용합니다.")
    if args.final and not (args.out/"scores.json").is_file():
        raise SystemExit(f"{args.out}/scores.json이 없습니다. 4교시 학습을 먼저 완료하고 --out 경로를 확인하세요.")
    if args.final:
        final(args.out)
    else:
        train(args.device, args.epochs, args.out, args.models)
