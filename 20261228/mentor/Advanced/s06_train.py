"""6교시 · python s06_train.py. 실행 중 실험노트.md의 A를 작성합니다."""
import time
from copy import deepcopy
import numpy as np
import torch
from torch import nn
import config as C
from utils.core import device, seed_all, save_csv, save_pt, write_json, settings, note, sync, output
from utils.data_loader import batches, macro
from s04_data import prepare, datasets
from s05_model import Model


def make_tools(model, lr):
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    scheduler = torch.optim.lr_scheduler.StepLR(opt, step_size=10, gamma=0.5)
    return opt, scheduler


@torch.no_grad()
def evaluate(model, ds):
    model.eval()
    # 검증에서는 Dropout을 끕니다. 마지막 배치까지 합친 뒤 사례 수로 평균을 냅니다.
    scores = torch.cat([model(x.to(device())).cpu() for x in ds.x.split(1024)])
    loss = nn.functional.cross_entropy(scores, ds.y).item()
    pred = scores.argmax(1)
    acc = (pred == ds.y).double().mean().item()
    f1 = macro(ds.y.numpy(), pred.numpy(), scores.shape[1])
    if not np.isfinite(loss):
        raise SystemExit("손실이 유한하지 않습니다. 입력 단위, 표준화와 학습률을 점검하세요.")
    return scores, loss, acc, f1


def train_batch(model, opt, x, y, trace=False):
    model.train()
    x, y = x.to(device()), y.to(device())
    # 해설 20261228-A-06-01 · 이전 배치 기울기 비우기 [필수]
    # 원리   기울기는 기본적으로 누적됩니다. 배치 단위로 갱신하는 이 수업에서는 직전 배치의 기울기를 비워 현재 배치의 영향을 독립적으로 계산합니다.
    # 지도   이번 배치의 순전파 전에 호출합니다. 다음 줄의 logits 계산은 그대로 둡니다.
    # 확인   이번 배치의 역전파로 새 기울기가 생성됩니다.
    opt.zero_grad(set_to_none=True)
    logits = model(x)
    loss = nn.functional.cross_entropy(logits, y)
    # 해설 20261228-A-06-02 · 손실을 각 층에 전달 [필수]
    # 원리   역전파가 손실을 줄일 방향을 계산하면 옵티마이저가 그 정보를 사용해 가중치를 조정합니다. Adam은 이전 기울기의 통계도 사용하므로 한 번의 단순 뺄셈과 갱신량이 다를 수 있습니다.
    # 지도   텐서의 .backward()를 사용합니다. 아래에 이미 있는 opt.step()을 이 줄에 추가하지 마세요.
    # 확인   first_step.json에서 첫 가중치의 기울기와 갱신 전후 값을 비교하세요.
    loss.backward()
    if trace:
        grad = {name: layer.weight.grad.norm().item() for name, layer in model.named_modules()
                if isinstance(layer, nn.Linear)}
        first = next(model.parameters())
        before, slope = first[0, 0].item(), first.grad[0, 0].item()
    opt.step()
    if trace:
        stats = dict(before=before, gradient=slope, after=first[0, 0].item(),
                     batch_loss=loss.item(), layer_norms=grad)
        print(f"첫 가중치 {before:.6f}  기울기 {slope:.6f}  갱신 뒤 {stats['after']:.6f}")
        return stats


def fit(pack, seed, lr, scaled=True, drop=0.0, live=False):
    seed_all(seed)
    d = pack[0]
    if C.EPOCHS < 1 or lr <= 0 or C.PATIENCE < 1:
        raise SystemExit("EPOCHS, 학습률, PATIENCE를 양수로 지정하세요.")
    train, valid = datasets(pack, scaled)
    loader = batches(train, C.BATCH_SIZE, seed)
    model = Model(len(d.columns), len(d.classes), drop).to(device())
    opt, scheduler = make_tools(model, lr)
    history, best, waiting, updates = [], None, 0, 0
    first = None
    sync()
    start = time.perf_counter()
    for epoch in range(C.EPOCHS + 1):
        lr_now = opt.param_groups[0]["lr"]
        # 0회는 학습 전 출발점입니다. 최적 모델 후보에는 넣지 않습니다.
        if epoch:
            for x, y in loader:
                record = train_batch(model, opt, x, y, trace=live and updates == 0)
                if record is not None:
                    first = record
                    write_json("first_step.json", record)
                updates += 1
            if scheduler is not None:
                scheduler.step()
        _, tl, ta, _ = evaluate(model, train)
        scores, vl, va, vf = evaluate(model, valid)
        row = dict(epoch=epoch, updates=updates, lr=lr_now, train_loss=tl, val_loss=vl,
                   train_acc=ta, val_acc=va, val_f1=vf, w00=next(model.parameters())[0, 0].item())
        history.append(row)
        if live:
            save_csv("training_log.csv", history)
            print(f"{epoch:02d}회  훈련 {ta:7.2%}  검증 {va:7.2%}  검증 손실 {vl:.5f}  F1 {vf:.4f}", flush=True)
        if epoch == 0:
            continue
        if best is None or vl < best["row"]["val_loss"]:
            state = deepcopy(model.state_dict())
            best = dict(state=state, row=row.copy(), logits=scores.clone())
            waiting = 0
        else:
            waiting += 1
        # 해설 20261228-A-06-03 · 중단 시점 결정 [필수]
        # 원리   검증 손실을 갱신할 때마다 대기 횟수가 0이 됩니다. 마지막 학습 시점과 보관할 최저 손실 시점이 다른 이유를 학습 기록에서 확인할 수 있습니다.
        # 지도   결과는 참 또는 거짓입니다. 같을 때도 멈추는 비교 연산자를 사용하세요.
        # 확인   기본값 8에서 7회는 계속하고 8회는 멈춥니다.
        should_stop = waiting >= C.PATIENCE
        if should_stop:
            break
    sync()
    # CPU에서도 불러올 수 있는 형태로 고정합니다.
    best["state"] = {k: v.detach().cpu() for k, v in best["state"].items()}
    best["seconds"] = time.perf_counter() - start
    best["end"] = history[-1]["epoch"]
    return best, history, first


def main():
    from utils.visualization import curves, gradients
    from utils.evidence import progress
    pack = prepare()
    if (output() / "frozen.pt").exists():
        raise SystemExit("이미 모델이 확정된 폴더입니다. 새 실험은 .env의 RUN_NAME을 바꾸고 4교시부터 진행하세요.")
    meta = settings()
    meta.update(split=[len(p) for p in pack[1:4]], columns=pack[0].columns,
                classes=pack[0].classes, sha256=pack[0].digest)
    write_json("train_config.json", meta)
    note(6, "A. 데이터, 가설, 관찰할 지표를 적으세요. 숫자는 실행 후 확인합니다.")
    progress(pack, "6교시 시작")
    best, history, first = fit(pack, C.SEED, C.LEARNING_RATE, live=True)
    save_pt("best.pt", dict(**best, **meta))
    curves(history, best["row"]["epoch"])
    gradients(first["layer_norms"])
    progress(pack, "6교시 완료", history, best["row"])
    print("검증 손실 최저 회차", best["row"]["epoch"], "마지막 회차", best["end"],
          "갱신 횟수", history[-1]["updates"])
    print("A의 관찰 결과를 채우세요.", output() / "실행근거.md")


if __name__ == "__main__":
    main()
