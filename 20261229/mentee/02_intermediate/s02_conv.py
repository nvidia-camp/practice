"""2교시 · Intermediate · 23쪽 실습. 실행 전 guides/02_합성곱_검산.md를 읽으세요."""

# 학습 전의 필터로 한 번만 계산합니다. 이 필터는 4교시 모델에 복사하지 않습니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)

    for width in (16, 64):
        # TODO 20261229-I-02-01 · 필터 수 변경 [필수]
        # 입력　width가 16과 64로 바뀝니다.
        # 할 일　반복문 안에서 매번 새 nn.Conv2d를 conv에 넣으세요. 입력은 3, 출력은 width,
        # 　　　커널은 3, 패딩은 1이고 편향을 포함합니다.
        # 확인　공간은 128 × 128이고 출력 채널만 바뀝니다.
        raise NotImplementedError("TODO 20261229-I-02-01 · 필터 수 변경")
        # TODO 20261229-I-02-02 · 편향까지 집계 [필수]
        # 입력　conv.weight와 conv.bias는 서로 다른 텐서입니다.
        # 할 일　conv.weight와 conv.bias 각각의 numel()을 구하세요. 두 원소 수를 더해 정수
        # 　　　total에 담습니다.
        # 확인　width가 16이면 448개, 64이면 1,792개입니다.
        raise NotImplementedError("TODO 20261229-I-02-02 · 편향까지 집계")
        print(width, conv(x).shape, total)
        assert total == width * 28 and conv(x).shape == (1, width, 128, 128)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s02", *sys.argv[1:]])
