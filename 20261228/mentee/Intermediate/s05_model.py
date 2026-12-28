"""5교시 · 선택한 신경망만 정의합니다. 다음 세 교시에도 이 클래스를 사용합니다."""
import torch
from torch import nn
import config as C
from utils.core import seed_all, device, output
from s04_data import prepare, datasets


def stage(n_in, n_out, p):
    # TODO 20261228-I-05-01 · 배치 정규화 [필수]
    # 할 일  직전 층이 내보낸 n_out개 특징을 처리할 nn.BatchNorm1d를 norm에 저장하세요.
    # 힌트   필요한 수는 한 행의 특징 수입니다. 배치 크기나 입력 너비 n_in을 넣지 마세요.
    # 확인   출력의 열 수는 n_out 그대로입니다. 학습 파라미터는 특징마다 2개입니다.
    raise NotImplementedError("TODO 20261228-I-05-01 · 배치 정규화 — 이 줄 전체를 바꾸세요.")
    # TODO 20261228-I-05-02 · 훈련 때 일부 가리기 [필수]
    # 할 일  가릴 확률 p를 받는 nn.Dropout 모듈을 mask에 저장하세요.
    # 힌트   p는 가리는 비율입니다. 첫 단계와 다음 단계가 서로 다른 p를 전달합니다.
    # 확인   훈련에서 일부 값이 0이 되고 평가에서는 그대로 전달됩니다.
    raise NotImplementedError("TODO 20261228-I-05-02 · 훈련 때 일부 가리기 — 이 줄 전체를 바꾸세요.")
    return nn.Sequential(nn.Linear(n_in, n_out), norm, nn.ReLU(), mask)


class Model(nn.Module):
    def __init__(self, n_inputs, n_classes, drop=0.0):
        super().__init__()
        self.first = stage(n_inputs, 64, 0.3)
        self.second = stage(64, 32, 0.2)
        self.third = nn.Linear(32, 16)
        self.relu = nn.ReLU()
        self.head = nn.Linear(16, n_classes)
        self.dropout = nn.Dropout(drop)  # 7교시 실험용 추가 Dropout

    def forward(self, x):
        x = self.first(x)
        x = self.second(x)
        x = self.relu(self.third(x))
        return self.head(self.dropout(x))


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
