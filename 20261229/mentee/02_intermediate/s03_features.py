"""3교시 · Intermediate · 32쪽 실습. 실행 전 guides/03_특징과_분류기.md를 읽으세요."""

# 공통 입력 h는 사진 한 장에 필터 8개를 적용한 결과입니다. 채널 수와 공간 크기를 따로 봅니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)
    h = nn.Conv2d(3, 8, 3, padding=1)(x).relu()

    # TODO 20261229-I-03-01 · 두 층을 연결 [필수]
    # 입력　h의 채널 수는 8입니다.
    # 할 일　nn.Sequential로 채널 8개를 받는 nn.BatchNorm2d와
    # 　　　nn.Dropout(0.4)을 순서대로 묶어 block에 담습니다.
    # 확인　첫 모듈의 running_mean에는 8개 값이 있습니다.
    raise NotImplementedError("TODO 20261229-I-03-01 · 두 층을 연결")
    for is_train in (True, False):
        # TODO 20261229-I-03-02 · 학습과 평가 모드 전환 [필수]
        # 입력　is_train이 True와 False로 바뀝니다.
        # 할 일　반복할 때마다 block.train에 is_train을 넘기세요. 첫 층의 running_mean을
        # 　　　복제해 before에 저장한 뒤 아래 두 호출을 비교합니다.
        # 확인　훈련 모드에서는 누적 평균이 바뀌고, 평가 모드에서는 그대로입니다. 같은 입력의 두 출력도
        # 　　　대조합니다.
        raise NotImplementedError("TODO 20261229-I-03-02 · 학습과 평가 모드 전환")
        first, second = block(h), block(h)
        changed = not torch.equal(before, block[0].running_mean)
        print(
            "훈련 여부",
            is_train,
            "통계 변화",
            changed,
            "출력 동일",
            torch.equal(first, second),
        )
        assert changed == is_train and torch.equal(first, second) != is_train


if __name__ == "__main__":
    import sys
    from vision import main

    main(["s03", *sys.argv[1:]])
