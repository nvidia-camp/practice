"""2교시 · basic · 23쪽 실습. 실행 전 guides/02_합성곱_검산.md를 읽으세요."""

# 학습 전의 필터로 한 번만 계산합니다. 이 필터는 4교시 모델에 복사하지 않습니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)

    # TODO 20261229-B-02-01 · 한 칸 대신 두 칸씩 이동 [필수]
    # 입력　x는 [1,3,128,128]입니다. 필터는 32개, 커널은 3입니다.
    # 할 일　nn.Conv2d로 입력 3채널과 출력 32채널을 연결하세요. 커널 3과 패딩 1을 유지하고 이동
    # 　　　간격만 2로 바꿔 conv에 담습니다.
    # 확인　출력 공간 크기가 64 × 64로 줄어듭니다.
    raise NotImplementedError("TODO 20261229-B-02-01 · 한 칸 대신 두 칸씩 이동")
    z = conv(x)
    print("필터", conv.weight.shape, "출력", z.shape)
    assert z.shape == (1, 32, 64, 64)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s02", *sys.argv[1:]])
