"""3교시 · basic · 32쪽 실습. 실행 전 guides/03_특징과_분류기.md를 읽으세요."""

# 공통 입력 h는 사진 한 장에 필터 8개를 적용한 결과입니다. 채널 수와 공간 크기를 따로 봅니다.
# 훈련되지 않은 특징이므로 분류 성능을 해석하지 않고 연산의 동작에 집중합니다.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)
    h = nn.Conv2d(3, 8, 3, padding=1)(x).relu()

    # 해설 20261229-B-03-01 · 풀링과 공간 평균 [필수]
    # 이유　가까운 영역에서 강한 반응을 남긴 다음 채널마다 특징 하나로 요약합니다.
    # 사용법　MaxPool2d(2)는 기본 간격도 2입니다. AdaptiveAvgPool2d(1)의 1은 목표
    # 　　　출력 크기 1×1입니다.
    # 확인　공간 크기가 128 → 64 → 1이 됩니다. 채널 수는 8입니다.
    pooled = nn.MaxPool2d(2)(h)
    gap = nn.AdaptiveAvgPool2d(1)(pooled)
    # 해설 20261229-B-03-02 · 첫 채널 검산 [필수]
    # 이유　배치나 채널을 함께 평균 내면 GAP가 채널별로 계산한 값과 달라집니다.
    # 사용법　pooled[0,0]은 한 장의 첫 채널입니다. mean()으로 4,096개 값을 하나로 만들고
    # 　　　gap[0,0,0,0]과 대조합니다.
    # 확인　direct와 gap[0,0,0,0]은 같습니다.
    direct = pooled[0, 0].mean()
    print(h.shape, pooled.shape, gap.shape, direct.item(), gap[0, 0, 0, 0].item())
    assert pooled.shape == (1, 8, 64, 64) and gap.shape == (1, 8, 1, 1)
    torch.testing.assert_close(direct, gap[0, 0, 0, 0])


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s03", *sys.argv[1:]])
