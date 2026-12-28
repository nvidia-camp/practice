"""공통 BeanNet 비교용. 선택 모델의 체크포인트와 시험 자료는 사용하지 않습니다."""
import argparse
import torch
from torch import nn
import config as C
from s04_data import prepare, datasets
from utils.data_loader import batches
from utils.core import device, seed_all, save_csv


class BeanNet(nn.Module):
    def __init__(self, inputs, classes):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(inputs, 32), nn.ReLU(), nn.Linear(32, 16),
                                 nn.ReLU(), nn.Linear(16, classes))

    def forward(self, x):
        return self.net(x)


def observe(live):
    from s06_train import evaluate
    pack = prepare()
    seed_all(C.SEED)
    d = pack[0]
    tr, va = datasets(pack)
    net = BeanNet(len(d.columns), len(d.classes)).to(device())
    opt = torch.optim.Adam(net.parameters(), lr=C.LEARNING_RATE)
    loader = batches(tr, C.BATCH_SIZE, C.SEED)
    rows = []
    for epoch in range(1 + (C.EPOCHS if live else 0)):
        if epoch:
            net.train()
            for x, y in loader:
                opt.zero_grad(set_to_none=True)
                loss = nn.functional.cross_entropy(net(x.to(device())), y.to(device()))
                loss.backward()
                opt.step()
        _, vl, acc, f1 = evaluate(net, va)
        rows.append(dict(epoch=epoch, val_loss=vl, val_acc=acc, val_f1=f1))
        if epoch in (0, 1, 10, C.EPOCHS):
            print("공통 모델", epoch, f"검증 정확도 {acc:.2%}, 손실 {vl:.5f}")
    save_csv("common_live.csv" if live else "common_before.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["before", "live"])
    observe(parser.parse_args().mode == "live")
