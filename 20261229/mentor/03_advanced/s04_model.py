"""4교시 · Advanced · 43쪽 실습. 실행 전 guides/04_CNN_직접설계.md를 읽으세요."""

# 모델_구조.html에서 먼저 순서를 읽고, 아래 모델에 두 입력 크기를 차례로 통과시킵니다.
# build(k)는 선택한 구조를 만드는 함수입니다. run에서는 k=10으로 검산하고 5교시에는 실제 폴더 수를 전달합니다.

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
        # 해설 20261229-A-04-01 · 잔차 변환 [필수]
        # 이유　바로 전달되는 x와 더할 수 있도록 수정량 F(x)의 채널과 공간 크기를 유지합니다.
        # 사용법　c는 현재 채널 수입니다. self.f로 등록하면 내부 층의 가중치와 정규화 통계가 저장·복원에
        # 　　　포함됩니다.
        # 확인　두 합성곱 모두 크기와 채널을 유지합니다.
        self.f = nn.Sequential(conv_bn(c, c), nn.ReLU(), conv_bn(c, c))

    def forward(self, x):
        # 해설 20261229-A-04-02 · 우회 경로 결합 [필수]
        # 이유　입력 경로를 그대로 남기면 변환 경로가 필요한 수정량을 학습할 수 있습니다.
        # 사용법　배치, 채널, 높이, 너비가 모두 같은지 확인합니다. 크기 1인 축을 자동 확장해 의도하지 않은
        # 　　　덧셈을 하는 실수를 막습니다.
        # 확인　덧셈 직전과 반환값의 모양이 같습니다.
        update = self.f(x)
        assert x.shape == update.shape
        return torch.relu(x + update)


def advanced(k):
    layers = []
    a = 3
    for b in (32, 64, 128):
        # 해설 20261229-A-04-03 · 독립적인 세 블록 [필수]
        # 이유　채널 크기 변경을 잔차 블록 밖에서 끝내고 각 단계가 독립적으로 학습하도록 합니다.
        # 사용법　b는 32, 64, 128 순서입니다. 매번 새 Residual을 생성하며 a에 직전 출력 폭을
        # 　　　넘깁니다.
        # 확인　가중치를 공유하지 않는 블록 세 개가 생깁니다.
        layers.extend([conv_bn(a, b), nn.ReLU(), nn.MaxPool2d(2), Residual(b)])
        a = b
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
