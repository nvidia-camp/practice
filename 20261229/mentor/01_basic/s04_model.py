"""4교시 · basic · 43쪽 실습. 실행 전 guides/04_CNN_직접설계.md를 읽으세요."""

# 모델_구조.html에서 먼저 순서를 읽고, 아래 모델에 두 입력 크기를 차례로 통과시킵니다.
# build(k)는 선택한 구조를 만드는 함수입니다. run에서는 k=10으로 검산하고 5교시에는 실제 폴더 수를 전달합니다.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def head(channels, k):
    # 공간 평균 → 배치 축을 남긴 펼치기 → k개 점수입니다. 입력 크기가 달라도 특징 수는 channels입니다.
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def basic(k):
    # 해설 20261229-B-04-01 · 첫 블록 [필수]
    # 이유　첫 블록은 RGB에서 32가지 특징을 뽑고 그 특징이 강하게 나타난 위치를 요약합니다.
    # 사용법　커널 3과 패딩 1로 합성곱의 높이와 너비를 유지합니다. ReLU는 음수를 0으로 바꾸고 풀링은 한
    # 　　　변을 절반으로 줄입니다.
    # 확인　224 입력은 [B,32,112,112]가 됩니다.
    layers = [nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2)]
    # 해설 20261229-B-04-02 · 두 번째 블록과 분류기 [필수]
    # 이유　첫 블록의 32개 특징을 조합해 더 많은 패턴을 찾고 사진당 k개 원점수로 바꿉니다.
    # 사용법　두 번째 합성곱의 입력 폭은 직전 출력인 32입니다. Dropout(0.2)는 훈련 때 원소를
    # 　　　20% 확률로 가리고 head의 k는 클래스 수입니다.
    # 확인　k가 10이면 두 블록과 분류기의 파라미터 합은 20,042개입니다.
    layers.extend(
        [
            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Dropout(0.2),
            head(64, k),
        ]
    )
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
