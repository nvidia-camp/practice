"""7교시 · python s07_compare.py. 실험노트 B에 선정 규칙을 먼저 적습니다."""
import numpy as np
import torch
import config as C
from utils.core import note, write_json, save_csv, save_pt, settings, output
from utils.evidence import progress
from s04_data import prepare, baseline
from s06_train import fit


def trial_configs():
    base = dict(lr=C.LEARNING_RATE, scaled=True, drop=0.0)
    # 해설 20261228-A-07-01 · 추가 가림 설정 [필수]
    # 원리   원인을 추적하려면 한 번에 한 조건을 바꿉니다. 여기서 25%는 출력 직전 추가 모듈의 확률이며 이전 층의 가림 확률에 25%p를 더하는 계산이 아닙니다.
    # 지도   0에서 1 사이의 실수로 씁니다. base와 네트워크 내부의 기존 가림은 바꾸지 마세요.
    # 확인   compare.csv에서 drop 조건의 추가 가림만 0.25입니다.
    extra = 0.25
    return {"base": base, "raw": dict(base, scaled=False),
            "drop": dict(base, drop=extra), "slow": dict(base, lr=C.LEARNING_RATE / 10)}


def compare():
    pack = prepare()
    d, tr, va, te, scaler = pack
    if (output() / "frozen.pt").exists():
        raise SystemExit("확정된 모델이 있습니다. 8교시로 이동하거나 새 RUN_NAME으로 4교시부터 진행하세요.")
    history_file = output() / "best.pt"
    if not history_file.exists():
        raise SystemExit("같은 RUN_NAME으로 6교시부터 실행하세요.")
    previous = torch.load(history_file, map_location="cpu", weights_only=True)
    now = settings()
    if (previous["sha256"] != d.digest or previous["columns"] != d.columns or previous["classes"] != d.classes
            or any(previous[k] != now[k] for k in ("seed","batch_size","lr","epochs","level","device"))):
        raise SystemExit("6교시와 자료 또는 실험 조건이 달라졌습니다. 6교시를 다시 실행하세요.")
    count = check_design(len(d.columns), len(d.classes))
    model, ref_acc, ref = baseline(pack)
    configs = trial_configs()
    seeds = [C.SEED, *C.EXTRA_SEEDS]
    if len(set(seeds)) != 3 or len(seeds) != 3:
        raise SystemExit("대표 시드 하나와 서로 다른 추가 시드 두 개가 필요합니다.")
    note(7, "B. 실행 전에 정한 선정 기준과 비교 조건을 기록하세요. 시험 자료는 아직 열지 않습니다.")
    run = settings()
    run.update(seeds=seeds, configs=configs, sha256=d.digest, ml_f1=ref, ml_acc=ref_acc)
    write_json("compare_plan.json", run)
    progress(pack, "7교시 시작", plan=run)
    rows, rank, reps = [], {}, {}
    for name, cfg in configs.items():
        values = []
        for seed in seeds:
            best, log, _ = fit(pack, seed, **cfg)
            r = best["row"]
            values.append((r["val_f1"], r["val_loss"]))
            rows.append(dict(name=name, seed=seed, **cfg, best_epoch=r["epoch"],
                             end_epoch=best["end"], val_loss=r["val_loss"],
                             val_acc=r["val_acc"], val_f1=r["val_f1"], seconds=best["seconds"]))
            if seed == C.SEED:
                reps[name] = best
            save_csv("compare.csv", rows)
            print(f"{len(rows):2d}/12  {name:5}  seed={seed}  검증 F1={r['val_f1']:.4f}  손실={r['val_loss']:.5f}", flush=True)
        f1, loss = np.mean(values, axis=0)
        # 튜플은 왼쪽부터 비교합니다. 손실은 작을수록 좋으므로 부호를 뒤집습니다.
        rank[name] = (float(f1), -float(loss))
    # 해설 20261228-A-07-02 · 검증 기준으로 조건 고르기 [필수]
    # 원리   튜플은 왼쪽부터 비교합니다. 손실 앞에 음수 부호를 붙여 둔 덕분에 두 번째 항목도 큰 값이 실제로는 더 작은 손실을 의미합니다.
    # 지도   max에 rank를 넘기고 key에는 각 이름의 값을 가져오는 rank.get을 지정하세요.
    # 확인   평균 F1이 크고 동점이면 평균 손실이 작은 조건 이름이 나옵니다.
    winner = max(rank, key=rank.get)
    # 해설 20261228-A-07-03 · 인계 모델 선택 [필수]
    # 원리   선정 규칙을 시험 전에 정해 두어야 모델을 고르는 과정에 시험 성적이 스며들지 않습니다. DNN의 대표 가중치는 가장 좋은 시드를 고르지 않고 정한 시드에서 꺼냅니다.
    # 지도   앞은 세 시드의 평균 검증 Macro F1, 뒤는 로지스틱 회귀의 검증 Macro F1입니다.
    # 확인   같으면 ML입니다. 시험 결과는 사용하지 않습니다.
    choice = "DNN" if rank[winner][0] > ref else "ML"
    final = reps[winner]  # 가장 운 좋은 시드를 고르지 않고 처음 정한 대표만 씁니다.
    run.update(dnn=winner, selected=choice, best_epoch=final["row"]["epoch"],
               summary={k: dict(mean_f1=v[0], mean_loss=-v[1]) for k, v in rank.items()})
    project, project_summary = paired_experiment(pack, seeds, count)
    run["project"] = project_summary
    frozen = dict(project=project, version=1, training_approved=False, purpose="classroom", level=C.LEVEL, config=configs[winner], winner=winner,
                  state=final["state"], val_logits=final["logits"], selected=choice,
                  columns=d.columns, classes=d.classes, digest=d.digest, target=C.TARGET_COLUMN,
                  mean=torch.tensor(scaler.mean_), std=torch.tensor(scaler.scale_),
                  val_ids=va.tolist(), test_ids=te.tolist(), seed=C.SEED,
                  ml_w=torch.tensor(model.coef_), ml_b=torch.tensor(model.intercept_),
                  ml_class=model.classes_.tolist(), epoch=final["row"]["epoch"])
    write_json("run.json", run)
    save_csv("ranking.csv", [dict(name=k, **v) for k, v in run["summary"].items()])
    progress(pack, "7교시 완료", plan=run)
    from utils.evidence import write
    write(f"\n### 내 신경망 · 잔차 연결 검증\n\n너비 {WIDTH} · 독립 블록 2개 · 각 {count:,}개 파라미터 · 5회 학습"
          f"\n\n시드별 B − A 검증 Macro F1 차이의 평균 {project_summary['mean_delta_f1']:+.5f}"
          "\n\nB와 대표 시드를 미리 고정했습니다. 인계 모델은 앞의 선택 규칙을 유지합니다.\n", "a")
    save_pt("frozen.pt", frozen)
    print("검증으로 정한 DNN 조건", winner, "채택 모델", choice)
    print("B의 선정 근거를 채우세요.", output() / "실행근거.md")


# ── 7교시 ② 내 신경망 만들기 ──────────────────────────────────
# 첫 모델과 똑같은 분할, 표준화, 학습 함수를 사용합니다.
from torch import nn
from utils.core import seed_all, device
from utils.data_loader import batches
from s04_data import datasets
from s06_train import train_batch, evaluate

WIDTH = 16  # 8 또는 16 중 선택하고 실험노트에 선택 이유를 적으세요.


class Block(nn.Module):
    """입력 32칸 → 안쪽 width칸 → 다시 32칸. B에서만 입력을 더합니다."""
    def __init__(self, width, skip):
        super().__init__()
        self.skip = skip
        self.down = nn.Sequential(nn.Linear(32, width), nn.BatchNorm1d(width),
                                  nn.ReLU(), nn.Dropout(0.2))
        # 해설 20261228-A-07-04 · 32칸으로 되돌리기 [필수]
        # 원리   원본 32개와 같은 위치끼리 더하기 위해 수정량의 마지막 축을 32개로 복원합니다. width를 8로 바꿔도 같은 코드가 실행되도록 인자로 받은 너비를 사용합니다.
        # 지도   nn.Linear(받는 칸 수, 보내는 칸 수) 순서입니다. 위의 WIDTH가 생성자의 width로 전달됩니다.
        # 확인   블록 안에서 [8, width]가 [8, 32]가 됩니다. 여기서 8은 검사할 행 수입니다.
        self.up = nn.Linear(width, 32)

    def forward(self, x):
        delta = self.up(self.down(x))
        if not self.skip:
            return torch.relu(delta)  # A는 새로 계산한 값만 보냅니다.
        # 해설 20261228-A-07-05 · 수정량을 원래 특징에 더하기 [필수]
        # 원리   새 층이 수정할 부분만 표현할 수 있는 경로를 둡니다. 수정량이 0이면 B는 양의 입력을 그대로 전달하지만 A는 0을 전달합니다. 학습 초기에 첫 층까지 전해지는 신호도 달라질 수 있습니다.
        # 지도   바로 위의 A는 delta만 씁니다. 한 줄로 return 뒤에 계산한 결과를 적으세요.
        # 확인   x가 [3, 1], delta가 [−1, 2]이면 B는 [2, 3]입니다. A는 [0, 2]입니다.
        return torch.relu(x + delta)


class MyNet(nn.Module):
    """두 모델은 연결 한 곳의 규칙만 다릅니다. 가중치의 개수는 같습니다."""
    def __init__(self, inputs, classes, width, skip):
        super().__init__()
        self.stem = nn.Sequential(nn.Linear(inputs, 32), nn.ReLU())
        # 해설 20261228-A-07-06 · 내 신경망에 블록 두 개 넣기 [필수]
        # 원리   두 블록이 모양만 같고 가중치는 독립적이어야 각 단계가 서로 다른 수정을 학습합니다. A와 B에 같은 시드를 쓰면 초기 가중치와 배치 순서를 맞춰 연결의 효과를 살필 수 있습니다.
        # 지도   nn.Sequential(첫 모듈, 둘째 모듈) 모양입니다. 같은 객체를 두 번 쓰지 마세요.
        # 확인   검사에서 독립 블록 2개가 나옵니다. Dry Bean에서 너비 16은 3,399개, 8은 2,327개입니다.
        self.blocks = nn.Sequential(Block(width, skip), Block(width, skip))
        self.head = nn.Sequential(nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, classes))

    def forward(self, x):
        x = self.stem(x)
        x = self.blocks(x)
        return self.head(x)


def require(ok, text):
    if not ok:
        raise SystemExit(text)


@torch.no_grad()
def check_design(inputs=16, classes=7):
    """수 분간 학습하기 전에 세 군데를 순서대로 점검합니다."""
    require(WIDTH in (8, 16), "WIDTH는 8 또는 16을 고르세요.")
    seed_all(C.SEED)
    x = torch.randn(8, 32)
    first = Block(WIDTH, True).eval()
    require(isinstance(getattr(first, "up", None), nn.Linear) and
            (first.up.in_features, first.up.out_features) == (WIDTH, 32),
            "① self.up이 안쪽 너비를 받아 32칸을 반환하는지 확인하세요.")
    first(x)  # ②가 미완성이라면 이곳에서 해당 문항 번호를 보여 줍니다.
    for skip in (False, True):
        model = MyNet(inputs, classes, WIDTH, skip).eval()
        blocks = getattr(model, "blocks", None)
        require(isinstance(blocks, nn.Sequential) and len(blocks) == 2,
                "③ self.blocks에 서로 다른 블록 두 개를 차례로 넣으세요.")
        a, b = blocks
        require(isinstance(a, Block) and isinstance(b, Block) and
                not set(a.parameters()).intersection(b.parameters()),
                "③ 같은 객체를 두 번 사용했습니다. Block을 각각 생성하세요.")
        for block in blocks:
            require(block.skip == skip, "③ 각 블록에 현재의 skip 값을 전달하세요.")
            delta = block.up(block.down(x))
            actual = block(x)
            expected = (x + delta if skip else delta).clamp_min(0)
            require(isinstance(actual, torch.Tensor) and actual.shape == x.shape
                    and torch.allclose(actual, expected),
                    "② B에서 원래 특징과 수정량을 먼저 더한 다음 ReLU를 적용하세요.")
        out = model(torch.zeros(8, inputs))
        require(out.shape == (8, classes), "마지막 층의 너비는 품종 수와 같아야 합니다.")
    n = sum(p.numel() for p in model.parameters())
    print(f"구조 통과 | {inputs} → 32 → [32 → {WIDTH} → 32] × 2 → 16 → {classes} | 각 {n:,}개")
    print(f"검사 배치 8건 | [8, {inputs}] → [8, {classes}] | 독립 블록 2개")
    return n


def paired_experiment(pack, seeds, count):
    """시드별로 같은 출발점에서 A와 B를 각각 5회 학습합니다."""
    d = pack[0]
    train, valid = datasets(pack, scaled=True)
    rows, gaps = [], []
    chosen = None
    for seed in seeds:
        scores = []
        for label, skip in (("A", False), ("B", True)):
            seed_all(seed)
            loader = batches(train, C.BATCH_SIZE, seed)
            net = MyNet(len(d.columns), len(d.classes), WIDTH, skip).to(device())
            opt = torch.optim.Adam(net.parameters(), lr=C.LEARNING_RATE)
            for epoch in range(5):
                for batch, (x, y) in enumerate(loader):
                    train_batch(net, opt, x, y)
                    if epoch == 0 and batch == 0:
                        # step 직후에도 첫 배치의 기울기는 다음 zero_grad 전까지 남아 있습니다.
                        grad = net.stem[0].weight.grad.norm().item()
            logits, loss, acc, f1 = evaluate(net, valid)
            scores.append(f1)
            rows.append(dict(seed=seed, path=label, width=WIDTH, blocks=2, params=count,
                             epochs=5, first_grad=grad, val_loss=loss, val_acc=acc, val_f1=f1))
            print(f"{label} · 시드 {seed} · 첫 층 기울기 {grad:.5f} · 검증 손실 {loss:.5f} · Macro F1 {f1:.5f}", flush=True)
            if skip and seed == C.SEED:
                # 시험 전에 정한 B와 대표 시드만 저장합니다. 성적을 보고 시드를 고르지 않습니다.
                chosen = dict(width=WIDTH, blocks=2, seed=seed, epochs=5, params=count,
                              state={k: v.detach().cpu() for k, v in net.state_dict().items()},
                              val_logits=logits.clone())
        gaps.append(scores[1] - scores[0])
    save_csv("residual_compare.csv", rows)
    summary = dict(width=WIDTH, blocks=2, params=count, seeds=seeds, epochs=5,
                   scaled=True, optimizer="Adam", lr=C.LEARNING_RATE, path="B",
                   mean_delta_f1=sum(gaps) / len(gaps))
    print(f"같은 시드의 검증 Macro F1 차이(B − A) 평균 {summary['mean_delta_f1']:+.5f}")
    return chosen, summary


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="블록만 점검하고 학습은 시작하지 않습니다.")
    if parser.parse_args().check:
        check_design()
    else:
        compare()
