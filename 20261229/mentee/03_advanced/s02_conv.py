"""2교시 · Advanced · 23쪽 실습. 실행 전 guides/02_합성곱_검산.md를 읽으세요."""

# 학습 전의 필터로 한 번만 계산합니다. 이 필터는 4교시 모델에 복사하지 않습니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)

    conv = nn.Conv2d(3, 32, 3, padding=1)
    z = conv(x)
    y0, x0 = 45, 78
    # TODO 20261229-A-02-01 · 가운데를 기준으로 패치 자르기 [필수]
    # 입력　x는 [B,C,H,W]입니다. y0는 행, x0는 열입니다.
    # 할 일　첫 사진의 세 채널을 모두 선택하세요. 행은 y0 전후 한 칸, 열은 x0 전후 한 칸을 포함한
    # 　　　3×3 영역을 patch에 담습니다.
    # 확인　patch.shape은 [3,3,3]입니다. 슬라이스의 끝은 포함되지 않습니다.
    raise NotImplementedError("TODO 20261229-A-02-01 · 가운데를 기준으로 패치 자르기")
    # TODO 20261229-A-02-02 · 첫 출력 한 칸 재현 [필수]
    # 입력　conv.weight[0]은 첫 필터이고 conv.bias[0]은 편향 하나입니다.
    # 할 일　patch와 conv.weight의 0번 필터를 원소별로 곱해 모두 더하세요. 0번 편향을 한 번
    # 　　　더하고 스칼라 manual에 담습니다.
    # 확인　같은 출력 위치와 비교하세요. 절대·상대 허용 오차를 각각 1e-5로 둡니다.
    raise NotImplementedError("TODO 20261229-A-02-02 · 첫 출력 한 칸 재현")
    actual = z[0, 0, y0, x0]
    print(
        "직접 계산, 층 출력, 절대 차이",
        manual.item(),
        actual.item(),
        (manual - actual).abs().item(),
    )
    assert patch.shape == (3, 3, 3)
    torch.testing.assert_close(manual, actual, atol=1e-5, rtol=1e-5)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s02", *sys.argv[1:]])
