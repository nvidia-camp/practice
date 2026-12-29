"""2교시 · Intermediate · 23쪽 실습. 실행 전 guides/02_합성곱_검산.md를 읽으세요."""

# 학습 전의 필터로 한 번만 계산합니다. 이 필터는 4교시 모델에 복사하지 않습니다.
# 모델이 필터를 적용하는 위치를 예측시킨 뒤 출력 모양이나 직접 계산한 값을 대조합니다.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)

    for width in (16, 64):
        # 해설 20261229-I-02-01 · 필터 수 변경 [필수]
        # 이유　공간 크기를 고정하고 서로 다른 수의 필터를 비교합니다.
        # 사용법　첫 번째 인자는 입력 채널 3이고 두 번째는 출력 채널 width입니다. 반복할 때마다 새 층을
        # 　　　만들면 필터가 16개에서 64개로 달라집니다.
        # 확인　공간은 128 × 128이고 출력 채널만 바뀝니다.
        conv = nn.Conv2d(3, width, 3, padding=1)
        # 해설 20261229-I-02-02 · 편향까지 집계 [필수]
        # 이유　필터를 이미지의 모든 위치에 재사용하기 때문에 출력 픽셀 수를 가중치 수에 곱하지 않습니다.
        # 사용법　numel()은 텐서에 들어 있는 숫자의 개수입니다. 필터 하나는 가중치 3×3×3개와 편향 1개로
        # 　　　구성됩니다.
        # 확인　width가 16이면 448개, 64이면 1,792개입니다.
        total = conv.weight.numel() + conv.bias.numel()
        print(width, conv(x).shape, total)
        assert total == width * 28 and conv(x).shape == (1, width, 128, 128)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s02", *sys.argv[1:]])
