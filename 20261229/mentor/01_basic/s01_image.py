"""1교시 · basic · 12쪽 실습. 실행 전 guides/01_사진과_배치.md를 읽으세요."""

# 원본의 가운데 색을 먼저 확인하고 사진 한 장을 모델이 읽는 배치로 바꿉니다.
# 원본 픽셀 → 크기 변환 → 텐서 → 배치 순으로 출력과 코드 위치를 짚습니다.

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
    # 해설 20261229-B-01-01 · 한 장에 배치 축 추가 [필수]
    # 이유　원본 색과 사진 수를 구분하기 위해 축을 추가합니다. 픽셀 값과 원소 수는 그대로입니다.
    # 사용법　unsqueeze(0)의 0은 새 축을 맨 앞에 놓는 위치입니다. [C,H,W]가
    # 　　　[1,C,H,W]가 됩니다.
    # 확인　batch.shape은 [1,3,128,128]입니다. 사진 수만 앞에 추가됩니다.
    batch = x.unsqueeze(0)
    print("사진 → 배치", x.shape, batch.shape)
    assert tuple(batch.shape) == (1, 3, 128, 128)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s01", *sys.argv[1:]])
