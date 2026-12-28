"""5교시 · 선택한 신경망만 정의합니다. 다음 세 교시에도 이 클래스를 사용합니다."""
import torch
from torch import nn
import config as C
from utils.core import seed_all, device, output
from s04_data import prepare, datasets


class Model(nn.Module):
    def __init__(self, n_inputs, n_classes, drop=0.0):
        super().__init__()
        self.fc1 = nn.Linear(n_inputs, 32)
        self.fc2 = nn.Linear(32, 16)
        # TODO 20261228-B-05-01 · 품종 수만큼 점수 출력 [필수]
        # 할 일  이전 층의 16개 특징을 n_classes개의 점수로 바꾸는 nn.Linear를 self.head에 저장하세요.
        # 힌트   nn.Linear는 받는 칸 수, 보내는 칸 수 순서입니다. 출력층에는 Softmax를 붙이지 않습니다.
        # 확인   Dry Bean의 첫 배치는 [128, 7]입니다. 128은 콩의 개수입니다.
        raise NotImplementedError("TODO 20261228-B-05-01 · 품종 수만큼 점수 출력 — 이 줄 전체를 바꾸세요.")
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(drop)  # 기본 0. 7교시 한 조건에서만 확률을 높입니다.

    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        return self.head(self.dropout(x))  # 분류 점수를 그대로 반환합니다.


def audit():
    from architectures import inspect_layers
    seed_all(C.SEED)
    pack = prepare()
    d = pack[0]
    train, _ = datasets(pack)
    model = Model(len(d.columns), len(d.classes)).to(device())
    x = train.x[:C.BATCH_SIZE].to(device())
    y = train.y[:C.BATCH_SIZE].to(device())
    model.eval()
    inspect_layers(model, x, d)
    model.train()
    model.zero_grad(set_to_none=True)
    logits = model(x)
    assert logits.shape == (len(y), len(d.classes))
    loss = nn.functional.cross_entropy(logits, y)
    loss.backward()
    for name, layer in model.named_modules():
        if isinstance(layer, nn.Linear):
            print(name, list(layer.weight.shape), "가중치 기울기 크기", round(layer.weight.grad.norm().item(), 5))
    print("한 배치 검사", list(x.shape), "→", list(logits.shape), "손실", round(loss.item(), 5))
    print("결과", output())
    # 검사에 쓴 가중치는 6교시로 넘기지 않습니다. 같은 구조를 새로 초기화합니다.


if __name__ == "__main__":
    audit()
