"""5교시 · 선택한 신경망만 정의합니다. 다음 세 교시에도 이 클래스를 사용합니다."""
import torch
from torch import nn
import config as C
from utils.core import seed_all, device, output
from s04_data import prepare, datasets


def stage(n_in, n_out, p):
    return nn.Sequential(nn.Linear(n_in, n_out), nn.BatchNorm1d(n_out),
                         nn.ReLU(), nn.Dropout(p))


class ResidualBlock(nn.Module):
    def __init__(self):
        super().__init__()
        self.down = stage(64, 32, 0.2)
        # 해설 20261228-A-05-01 · 수정량 너비 복원 [필수]
        # 원리   가운데에서 특징을 압축해 변환하더라도 우회 경로의 입력과 위치별로 더하려면 같은 너비로 돌아와야 합니다. 이 복원층 역시 학습되는 가중치를 가집니다.
        # 지도   self.down이 64칸을 32칸으로 줄였습니다. 다음에 원래 입력과 더할 수 있어야 합니다.
        # 확인   입력과 수정량이 모두 [배치, 64]가 됩니다.
        self.up = nn.Linear(32, 64)
        self.norm = nn.BatchNorm1d(64)
        self.relu = nn.ReLU()

    def forward(self, x):
        z = self.down(x)
        delta = self.norm(self.up(z))
        # 해설 20261228-A-05-02 · 입력과 수정량 합치기 [필수]
        # 원리   원래 특징을 지나가게 두고 새 경로는 수정량을 학습합니다. 덧셈을 통해 기울기가 원래 입력으로도 전달될 수 있습니다. 뒤의 ReLU가 꺼지는 위치는 따로 고려합니다.
        # 지도   먼저 더하고 그다음 활성화합니다. 두 텐서를 옆으로 이어 붙이지 마세요.
        # 확인   출력 너비는 64입니다. 음수인 합은 0이 됩니다.
        return self.relu(x + delta)


class Model(nn.Module):
    def __init__(self, n_inputs, n_classes, drop=0.0):
        super().__init__()
        self.stem = stage(n_inputs, 64, 0.0)
        # 해설 20261228-A-05-03 · 독립 블록 세 개 연결 [필수]
        # 원리   각 블록은 바로 앞에서 변환된 표현을 받아 새 수정량을 학습합니다. 같은 객체를 세 번 호출하는 것과 독립적인 세 집합의 가중치를 만드는 것은 서로 다른 모델입니다.
        # 지도   한 객체를 반복해서 참조하면 가중치가 공유됩니다. 매번 생성자를 호출하세요.
        # 확인   blocks.0, blocks.1, blocks.2가 있고 총 15,527개 파라미터입니다.
        self.blocks = nn.Sequential(ResidualBlock(), ResidualBlock(), ResidualBlock())
        self.reduce = nn.Linear(64, 16)
        self.relu = nn.ReLU()
        self.drop = nn.Dropout(0.2)
        self.head = nn.Linear(16, n_classes)
        self.dropout = nn.Dropout(drop)  # 7교시 실험용 추가 Dropout

    def forward(self, x):
        h = self.blocks(self.stem(x))
        h = self.drop(self.relu(self.reduce(h)))
        return self.head(self.dropout(h))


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
