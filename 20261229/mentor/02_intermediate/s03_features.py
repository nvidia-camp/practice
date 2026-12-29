"""3교시 · Intermediate · 32쪽 실습. 실행 전 guides/03_특징과_분류기.md를 읽으세요."""

# 공통 입력 h는 사진 한 장에 필터 8개를 적용한 결과입니다. 채널 수와 공간 크기를 따로 봅니다.
# 훈련되지 않은 특징이므로 분류 성능을 해석하지 않고 연산의 동작에 집중합니다.

import torch
from torch import nn
from PIL import Image
from torchvision import transforms as T


def run(path):
    x = T.ToTensor()(T.Resize((128, 128))(Image.open(path).convert("RGB"))).unsqueeze(0)
    h = nn.Conv2d(3, 8, 3, padding=1)(x).relu()

    # 해설 20261229-I-03-01 · 두 층을 연결 [필수]
    # 이유　같은 입력으로 정규화의 누적 통계와 드롭아웃의 무작위 가림을 구분해 봅니다.
    # 사용법　BatchNorm2d의 8은 채널 수입니다. Dropout의 p=0.4는 훈련 중 원소마다 40%
    # 　　　확률로 0을 적용한다는 뜻입니다.
    # 확인　첫 모듈의 running_mean에는 8개 값이 있습니다.
    block = nn.Sequential(nn.BatchNorm2d(8), nn.Dropout(0.4))
    for is_train in (True, False):
        # 해설 20261229-I-03-02 · 학습과 평가 모드 전환 [필수]
        # 이유　검증할 때도 훈련 모드가 남아 있으면 매번 통계나 예측이 바뀔 수 있습니다.
        # 사용법　train(False)는 eval()과 같습니다. clone()으로 갱신 전 평균을 복사해야 원래
        # 　　　텐서가 바뀌어도 비교 기준이 남습니다.
        # 확인　훈련 모드에서는 누적 평균이 바뀌고, 평가 모드에서는 그대로입니다. 같은 입력의 두 출력도
        # 　　　대조합니다.
        block.train(is_train)
        before = block[0].running_mean.clone()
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
