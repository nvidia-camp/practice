"""3교시 · Advanced · 32쪽 실습. 실행 전 guides/03_특징과_분류기.md를 읽으세요."""

# 공통 입력 h는 사진 한 장에 필터 8개를 적용한 결과입니다. 채널 수와 공간 크기를 따로 봅니다.
# 훈련되지 않은 특징이므로 분류 성능을 해석하지 않고 연산의 동작에 집중합니다.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)
    h = nn.Conv2d(3, 8, 3, padding=1)(x).relu()

    # 해설 20261229-A-03-01 · 두 가지 출력층 [필수]
    # 이유　위치를 그대로 보존할 때와 채널별 평균을 낼 때 분류기 규모가 얼마나 바뀌는지 비교합니다.
    # 사용법　Flatten의 기본 시작 축은 1입니다. Linear의 입력 폭은 각 사진의 특징 수이고 출력 폭
    # 　　　10은 정답 종류 수입니다.
    # 확인　두 방식 모두 출력은 [1,10]입니다. 선형층의 입력 폭은 각각 131,072와 8입니다.
    flat = nn.Sequential(nn.Flatten(), nn.Linear(8 * 128 * 128, 10))
    gap = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(8, 10))
    for layer in (flat, gap):
        # 해설 20261229-A-03-02 · 파라미터 집계 [필수]
        # 이유　파라미터 텐서의 개수와 그 안에 든 숫자의 개수는 다릅니다.
        # 사용법　Linear의 가중치 수는 입력 폭×10입니다. 출력마다 편향 하나가 있으므로 마지막에 10을
        # 　　　더합니다.
        # 확인　1,310,730개와 90개입니다.
        count = sum(p.numel() for p in layer.parameters())
        print(count, layer(h).shape)
        assert count == (1310730 if layer is flat else 90)
    # 해설 20261229-A-03-03 · 다른 해상도에서 검증 [필수]
    # 이유　채널 수를 고정하고 공간 크기 변화에 대한 두 분류기의 반응을 봅니다.
    # 사용법　size=(224,224)는 변환 후 높이와 너비입니다. 특징 맵 자체를 확대해 앞의 합성곱 동작을
    # 　　　실험에서 분리합니다.
    # 확인　평균 방식만 두 크기 모두 [1,10]입니다.
    large = nn.functional.interpolate(h, size=(224, 224))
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
