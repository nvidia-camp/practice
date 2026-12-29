"""4교시 · basic · 43쪽 실습. 실행 전 guides/04_CNN_직접설계.md를 읽으세요."""

# 모델_구조.html에서 먼저 순서를 읽고, 아래 모델에 두 입력 크기를 차례로 통과시킵니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def head(channels, k):
    # 공간 평균 → 배치 축을 남긴 펼치기 → k개 점수입니다. 입력 크기가 달라도 특징 수는 channels입니다.
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def basic(k):
    # TODO 20261229-B-04-01 · 첫 블록 [필수]
    # 입력　입력은 RGB 3채널입니다. nn.Sequential 안에 넣을 층 목록을 만듭니다.
    # 할 일　파이썬 리스트 layers에 3→32 합성곱, ReLU, MaxPool2d(2) 모듈을 순서대로
    # 　　　넣으세요. 커널 3, 패딩 1, 편향을 사용합니다.
    # 확인　224 입력은 [B,32,112,112]가 됩니다.
    raise NotImplementedError("TODO 20261229-B-04-01 · 첫 블록")
    # TODO 20261229-B-04-02 · 두 번째 블록과 분류기 [필수]
    # 입력　layers 끝에 두 번째 블록을 더합니다. head(채널 수,k)는 위에 정의되어 있습니다.
    # 할 일　기존 layers에 extend로 32→64 합성곱, ReLU, MaxPool2d(2),
    # 　　　Dropout(0.2), head(64,k)를 추가하세요. 커널 3, 패딩 1을 유지합니다.
    # 확인　k가 10이면 두 블록과 분류기의 파라미터 합은 20,042개입니다.
    raise NotImplementedError("TODO 20261229-B-04-02 · 두 번째 블록과 분류기")
    return nn.Sequential(*layers)


build = basic

EXPECTED = 20042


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
        assert spatial == [side // 2, side // 4]


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s04", *sys.argv[1:]])
