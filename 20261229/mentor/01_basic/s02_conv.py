"""2교시 · basic · 23쪽 실습. 실행 전 guides/02_합성곱_검산.md를 읽으세요."""

# 학습 전의 필터로 한 번만 계산합니다. 이 필터는 4교시 모델에 복사하지 않습니다.
# 모델이 필터를 적용하는 위치를 예측시킨 뒤 출력 모양이나 직접 계산한 값을 대조합니다.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)

    # 해설 20261229-B-02-01 · 한 칸 대신 두 칸씩 이동 [필수]
    # 이유　필터 크기를 유지한 상태에서 이동 간격이 출력 위치 수에 미치는 영향을 분리합니다.
    # 사용법　stride=2는 두 칸씩 옮긴다는 뜻입니다. padding=1이면 한 변은 (128+2−3)을
    # 　　　2로 나눈 몫에 1을 더한 64입니다.
    # 확인　출력 공간 크기가 64 × 64로 줄어듭니다.
    conv = nn.Conv2d(3, 32, kernel_size=3, stride=2, padding=1)
    z = conv(x)
    print("필터", conv.weight.shape, "출력", z.shape)
    assert z.shape == (1, 32, 64, 64)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s02", *sys.argv[1:]])
