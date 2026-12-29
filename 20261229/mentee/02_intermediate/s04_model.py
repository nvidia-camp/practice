"""4교시 · Intermediate · 43쪽 실습. 실행 전 guides/04_CNN_직접설계.md를 읽으세요."""

# 모델_구조.html에서 먼저 순서를 읽고, 아래 모델에 두 입력 크기를 차례로 통과시킵니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def head(channels, k):
    # 공간 평균 → 배치 축을 남긴 펼치기 → k개 점수입니다. 입력 크기가 달라도 특징 수는 channels입니다.
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def pair(a, b):
    # TODO 20261229-I-04-01 · 채널 폭 변경 [필수]
    # 입력　a와 b는 이 블록의 입력과 출력 채널입니다.
    # 할 일　a에서 b로 바꾸는 합성곱, BatchNorm2d(b), ReLU를 layers에 차례로 담으세요.
    # 　　　커널 3, 패딩 1, bias=False를 지정합니다.
    # 확인　첫 묶음은 3채널을 32채널로 바꿉니다.
    raise NotImplementedError("TODO 20261229-I-04-01 · 채널 폭 변경")
    # TODO 20261229-I-04-02 · 폭을 유지한 채 한 번 더 계산 [필수]
    # 입력　현재 채널은 b입니다.
    # 할 일　layers.extend로 b→b 합성곱, BatchNorm2d(b), ReLU,
    # 　　　MaxPool2d(2)를 추가하세요. 커널 3, 패딩 1, bias=False입니다.
    # 확인　커널 3, 패딩 1, 편향 없음입니다. 블록당 한 번만 공간이 줄어듭니다.
    raise NotImplementedError("TODO 20261229-I-04-02 · 폭을 유지한 채 한 번 더 계산")
    return nn.Sequential(*layers)


def intermediate(k):
    # TODO 20261229-I-04-03 · 세 묶음 연결 [필수]
    # 입력　pair를 매번 새로 만듭니다.
    # 할 일　pair를 각각 새로 호출해 3→32, 32→64, 64→128 순서로 blocks 리스트에
    # 　　　넣으세요.
    # 확인　224 입력은 높이가 112, 56, 28로 줄고 채널은 32, 64, 128로 늘어납니다.
    raise NotImplementedError("TODO 20261229-I-04-03 · 세 묶음 연결")
    return nn.Sequential(*blocks, nn.Dropout(0.3), head(128, k))


build = intermediate

EXPECTED = 288746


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


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s04", *sys.argv[1:]])
