"""1교시 · Advanced · 12쪽 실습. 실행 전 guides/01_사진과_배치.md를 읽으세요."""

# 원본의 가운데 색을 먼저 확인하고 사진 한 장을 모델이 읽는 배치로 바꿉니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    with Image.open(path) as source:
        image = source.convert("RGB")
    # PIL은 가로와 세로 순으로 좌표를 받습니다. 크기 조정 전 원본에서 가운데 점을 읽습니다.
    center = (image.width // 2, image.height // 2)
    print("원본 W, H", image.size, "중앙 (x,y)", center, "RGB", image.getpixel(center))
    x = T.ToTensor()(T.Resize((128, 128))(image))
    # TODO 20261229-A-01-01 · 한 장에 배치 축 추가 [필수]
    # 입력　x는 [3,128,128]인 텐서입니다. 첫 번째 3은 RGB입니다.
    # 할 일　x 앞에 사진 수를 뜻하는 축 하나를 붙이세요. unsqueeze의 위치로 0을 지정해 batch에
    # 　　　담습니다.
    # 확인　batch.shape은 [1,3,128,128]입니다. 사진 수만 앞에 추가됩니다.
    raise NotImplementedError("TODO 20261229-A-01-01 · 한 장에 배치 축 추가")
    print("사진 → 배치", x.shape, batch.shape)
    assert tuple(batch.shape) == (1, 3, 128, 128)

    # TODO 20261229-A-01-02 · 회색 사진 만들기 [필수]
    # 입력　batch는 [1,3,128,128]입니다.
    # 할 일　batch를 T.Grayscale로 바꾸세요. num_output_channels를 1로 지정하고
    # 　　　gray에 담으세요. 원래 batch는 남겨 둡니다.
    # 확인　gray의 채널만 1이 됩니다.
    raise NotImplementedError("TODO 20261229-A-01-02 · 회색 사진 만들기")
    rgb_layer = nn.Conv2d(3, 8, 3, padding=1)
    try:
        rgb_layer(gray)
    except RuntimeError as err:
        print("의도적으로 재현한 불일치", str(err).splitlines()[0])
    else:
        raise AssertionError("회색 입력의 채널 수를 확인하세요.")
    # TODO 20261229-A-01-03 · 첫 층 수정 [필수]
    # 입력　입력 gray, 커널 3, 출력 채널 8, 패딩 1을 사용합니다.
    # 할 일　gray의 두 번째 축에서 입력 채널 수를 읽으세요. 출력 8, 커널 3, 패딩 1인
    # 　　　nn.Conv2d를 gray_layer에 담습니다.
    # 확인　두 경로의 출력은 모두 [1,8,128,128]입니다.
    raise NotImplementedError("TODO 20261229-A-01-03 · 첫 층 수정")
    assert gray_layer(gray).shape == rgb_layer(batch).shape == (1, 8, 128, 128)
    print("두 입력 모두 통과", gray_layer(gray).shape)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s01", *sys.argv[1:]])
