"""4교시 · Advanced · 43쪽 실습. 실행 전 guides/04_CNN_직접설계.md를 읽으세요."""

# 모델_구조.html에서 먼저 순서를 읽고, 아래 모델에 두 입력 크기를 차례로 통과시킵니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def head(channels, k):
    # 공간 평균 → 배치 축을 남긴 펼치기 → k개 점수입니다. 입력 크기가 달라도 특징 수는 channels입니다.
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def conv_bn(a, b):
    return nn.Sequential(nn.Conv2d(a, b, 3, padding=1, bias=False), nn.BatchNorm2d(b))


class Residual(nn.Module):
    def __init__(self, c):
        super().__init__()
        # TODO 20261229-A-04-01 · 잔차 변환 [필수]
        # 입력　conv_bn(a,b)는 합성곱과 정규화를 연결합니다.
        # 할 일　conv_bn(c,c), ReLU, conv_bn(c,c)를 nn.Sequential에 넣어
        # 　　　self.f로 등록하세요. 이 경로 안에서는 풀링하지 않습니다.
        # 확인　두 합성곱 모두 크기와 채널을 유지합니다.
        raise NotImplementedError("TODO 20261229-A-04-01 · 잔차 변환")

    def forward(self, x):
        # TODO 20261229-A-04-02 · 우회 경로 결합 [필수]
        # 입력　x와 self.f(x)는 배치·채널·공간이 모두 같아야 합니다.
        # 할 일　self.f(x)의 결과를 update에 저장하세요. 두 입력의 shape가 같은지 assert로
        # 　　　검사하고 x와 update의 합에 torch.relu를 적용해 반환하세요.
        # 확인　덧셈 직전과 반환값의 모양이 같습니다.
        raise NotImplementedError("TODO 20261229-A-04-02 · 우회 경로 결합")


def advanced(k):
    layers = []
    a = 3
    for b in (32, 64, 128):
        # TODO 20261229-A-04-03 · 독립적인 세 블록 [필수]
        # 입력　현재 폭 a를 b로 변경하고 공간을 절반으로 줄입니다.
        # 할 일　반복마다 layers.extend로 conv_bn(a,b), ReLU, MaxPool2d(2), 새
        # 　　　Residual(b)를 추가하세요. 다음 반복의 입력 a를 현재 출력 b로 갱신하세요.
        # 확인　가중치를 공유하지 않는 블록 세 개가 생깁니다.
        raise NotImplementedError("TODO 20261229-A-04-03 · 독립적인 세 블록")
    return nn.Sequential(*layers, head(128, k))


build = advanced

EXPECTED = 482730


@torch.no_grad()
def run(path):
    net = build(10).eval()
    count = sum(p.numel() for p in net.parameters())
    print(net, "파라미터", count)
    assert count == EXPECTED, (count, EXPECTED)
    for side in (128, 224):
        x = T.ToTensor()(
            T.Resize((side, side))(Image.open(path).convert("RGB"))
        ).unsqueeze(0)
        spatial = []
        for j, layer in enumerate(net):
            before = x.shape
            x = layer(x)
            print(j, layer.__class__.__name__, tuple(before), "→", tuple(x.shape))
            if x.ndim == 4 and before[-1] != x.shape[-1]:
                spatial.append(x.shape[-1])
        assert x.shape == (1, 10)
        assert spatial == [side // 2, side // 4] + [side // 8]

    blocks = [m for m in net if isinstance(m, Residual)]
    assert len(blocks) == len({id(b) for b in blocks}) == 3
    one = Residual(32)
    shared = nn.Sequential(one, one, one)
    distinct = nn.Sequential(*[Residual(32) for _ in range(3)])
    size = lambda model: sum(p.numel() for p in model.parameters())
    print("같은 폭 32에서 공유 / 독립", size(shared), size(distinct))
    assert size(distinct) == 3 * size(shared)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s04", *sys.argv[1:]])
