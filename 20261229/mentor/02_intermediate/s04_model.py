"""4교시 · Intermediate · 43쪽 실습. 실행 전 guides/04_CNN_직접설계.md를 읽으세요."""

# 모델_구조.html에서 먼저 순서를 읽고, 아래 모델에 두 입력 크기를 차례로 통과시킵니다.
# build(k)는 선택한 구조를 만드는 함수입니다. run에서는 k=10으로 검산하고 5교시에는 실제 폴더 수를 전달합니다.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def head(channels, k):
    # 공간 평균 → 배치 축을 남긴 펼치기 → k개 점수입니다. 입력 크기가 달라도 특징 수는 channels입니다.
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def pair(a, b):
    # 해설 20261229-I-04-01 · 채널 폭 변경 [필수]
    # 이유　첫 합성곱에서 다음 단계의 채널 수로 옮기고 정규화로 채널마다 출력의 분포를 조절합니다.
    # 사용법　BatchNorm2d(b)는 출력 채널별로 배율과 이동량을 학습합니다. 바로 앞 합성곱의 편향은
    # 　　　정규화에서 상쇄되어 생략합니다.
    # 확인　첫 묶음은 3채널을 32채널로 바꿉니다.
    layers = [nn.Conv2d(a, b, 3, padding=1, bias=False), nn.BatchNorm2d(b), nn.ReLU()]
    # 해설 20261229-I-04-02 · 폭을 유지한 채 한 번 더 계산 [필수]
    # 이유　공간을 줄이기 전에 한 번 더 주변 정보를 합칩니다. 연속된 3×3 합성곱 두 개는 5×5 범위의
    # 　　　영향을 받습니다.
    # 사용법　두 번째 층의 입력과 출력 채널은 모두 b입니다. 풀링은 두 연산이 끝난 뒤 한 번만 둡니다.
    # 확인　커널 3, 패딩 1, 편향 없음입니다. 블록당 한 번만 공간이 줄어듭니다.
    layers.extend(
        [
            nn.Conv2d(b, b, 3, padding=1, bias=False),
            nn.BatchNorm2d(b),
            nn.ReLU(),
            nn.MaxPool2d(2),
        ]
    )
    return nn.Sequential(*layers)


def intermediate(k):
    # 해설 20261229-I-04-03 · 세 묶음 연결 [필수]
    # 이유　앞 묶음의 출력 폭이 다음 묶음의 입력 폭과 맞아야 합니다.
    # 사용법　각 pair는 합성곱 2회와 풀링 1회를 담당합니다. *blocks는 리스트의 모듈을 순서대로
    # 　　　Sequential에 전달합니다.
    # 확인　224 입력은 높이가 112, 56, 28로 줄고 채널은 32, 64, 128로 늘어납니다.
    blocks = [pair(3, 32), pair(32, 64), pair(64, 128)]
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
