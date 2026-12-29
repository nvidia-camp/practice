"""2교시 · Advanced · 23쪽 실습. 실행 전 guides/02_합성곱_검산.md를 읽으세요."""

# 학습 전의 필터로 한 번만 계산합니다. 이 필터는 4교시 모델에 복사하지 않습니다.
# 모델이 필터를 적용하는 위치를 예측시킨 뒤 출력 모양이나 직접 계산한 값을 대조합니다.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)

    conv = nn.Conv2d(3, 32, 3, padding=1)
    z = conv(x)
    y0, x0 = 45, 78
    # 해설 20261229-A-02-01 · 가운데를 기준으로 패치 자르기 [필수]
    # 이유　출력 한 점에 기여한 입력 값 27개를 정확히 골라야 합성곱을 검산할 수 있습니다.
    # 사용법　x의 축은 사진, 채널, 행, 열 순서입니다. 슬라이스 끝은 빠지므로 중심에서 2를 더한 위치까지
    # 　　　씁니다.
    # 확인　patch.shape은 [3,3,3]입니다. 슬라이스의 끝은 포함되지 않습니다.
    patch = x[0, :, y0 - 1 : y0 + 2, x0 - 1 : x0 + 2]
    # 해설 20261229-A-02-02 · 첫 출력 한 칸 재현 [필수]
    # 이유　출력 한 칸은 세 색 채널이 보탠 값의 합과 필터 편향으로 결정됩니다.
    # 사용법　conv.weight[0]은 [3,3,3]입니다. sum()으로 27개 곱을 모두 더한 뒤
    # 　　　conv.bias[0]을 한 번만 더합니다.
    # 확인　같은 출력 위치와 비교하세요. 절대·상대 허용 오차를 각각 1e-5로 둡니다.
    manual = (patch * conv.weight[0]).sum() + conv.bias[0]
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
