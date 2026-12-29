"""3교시 · Advanced · 32쪽 실습. 실행 전 guides/03_특징과_분류기.md를 읽으세요."""

# 공통 입력 h는 사진 한 장에 필터 8개를 적용한 결과입니다. 채널 수와 공간 크기를 따로 봅니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)
    h = nn.Conv2d(3, 8, 3, padding=1)(x).relu()

    # TODO 20261229-A-03-01 · 두 가지 출력층 [필수]
    # 입력　채널 8개, 첫 맵 크기 128 × 128, 클래스 10개입니다.
    # 할 일　두 개의 nn.Sequential을 만듭니다. flat은 배치 축을 남겨 펼친 뒤
    # 　　　8×128×128에서 10으로, gap은 1×1 공간 평균 후 펼쳐 8에서 10으로 연결하세요.
    # 확인　두 방식 모두 출력은 [1,10]입니다. 선형층의 입력 폭은 각각 131,072와 8입니다.
    raise NotImplementedError("TODO 20261229-A-03-01 · 두 가지 출력층")
    for layer in (flat, gap):
        # TODO 20261229-A-03-02 · 파라미터 집계 [필수]
        # 입력　layer에는 마지막 분류 층이 포함됩니다.
        # 할 일　layer.parameters()에서 텐서를 하나씩 꺼내 각각의 numel()을 합산하세요. 정수
        # 　　　count에 저장하세요.
        # 확인　1,310,730개와 90개입니다.
        raise NotImplementedError("TODO 20261229-A-03-02 · 파라미터 집계")
        print(count, layer(h).shape)
        assert count == (1310730 if layer is flat else 90)
    # TODO 20261229-A-03-03 · 다른 해상도에서 검증 [필수]
    # 입력　h는 첫 해상도의 특징입니다.
    # 할 일　nn.functional.interpolate로 h의 가로·세로만 224로 바꾸세요. 새 특징 맵을
    # 　　　large에 담고 아래 두 분류기의 결과를 확인하세요.
    # 확인　평균 방식만 두 크기 모두 [1,10]입니다.
    raise NotImplementedError("TODO 20261229-A-03-03 · 다른 해상도에서 검증")
    assert gap(large).shape == (1, 10)
    try:
        flat(large)
    except RuntimeError as exc:
        print("예상한 직결 실패", str(exc).splitlines()[0])
    else:
        raise AssertionError("원래 해상도와 비교하세요.")


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s03", *sys.argv[1:]])
