"""3교시 · basic · 32쪽 실습. 실행 전 guides/03_특징과_분류기.md를 읽으세요."""

# 공통 입력 h는 사진 한 장에 필터 8개를 적용한 결과입니다. 채널 수와 공간 크기를 따로 봅니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)
    h = nn.Conv2d(3, 8, 3, padding=1)(x).relu()

    # TODO 20261229-B-03-01 · 풀링과 공간 평균 [필수]
    # 입력　h는 [1,8,128,128]입니다.
    # 할 일　h에 nn.MaxPool2d(2)를 적용해 pooled에 담으세요. 그 결과에
    # 　　　nn.AdaptiveAvgPool2d(1)을 적용해 gap에 담습니다.
    # 확인　공간 크기가 128 → 64 → 1이 됩니다. 채널 수는 8입니다.
    raise NotImplementedError("TODO 20261229-B-03-01 · 풀링과 공간 평균")
    # TODO 20261229-B-03-02 · 첫 채널 검산 [필수]
    # 입력　pooled의 모양은 [1,8,64,64]입니다. gap은 채널별 평균입니다.
    # 할 일　풀링을 마친 pooled에서 첫 사진의 첫 채널만 고르세요. 남은 64×64 값 전체의 평균을
    # 　　　direct에 담습니다.
    # 확인　direct와 gap[0,0,0,0]은 같습니다.
    raise NotImplementedError("TODO 20261229-B-03-02 · 첫 채널 검산")
    print(h.shape, pooled.shape, gap.shape, direct.item(), gap[0, 0, 0, 0].item())
    assert pooled.shape == (1, 8, 64, 64) and gap.shape == (1, 8, 1, 1)
    torch.testing.assert_close(direct, gap[0, 0, 0, 0])


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s03", *sys.argv[1:]])
