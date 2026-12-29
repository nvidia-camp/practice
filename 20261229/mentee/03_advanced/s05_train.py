"""5교시 · Advanced · 52쪽 실습. 실행 전 guides/05_GPU_학습.md를 읽으세요."""

# 4교시의 모델로 한 배치를 학습한 뒤 회차별 검증 기록으로 성능 변화를 읽습니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn


def train_step(net, opt, x, y):
    # 이전 배치에서 계산한 기울기가 이번 배치에 더해지지 않도록 비웁니다.
    opt.zero_grad(set_to_none=True)
    # TODO 20261229-A-05-01 · 손실 계산 [필수]
    # 입력　x는 [B,3,224,224]인 사진 묶음, y는 정답 번호 B개입니다. B는 배치에 들어 있는
    # 　　　사진 수입니다.
    # 할 일　net에 이미지 배치 x를 넣어 scores를 만드세요. 원점수와 정답 번호 y를 이 순서로
    # 　　　nn.functional.cross_entropy에 전달해 loss로 저장합니다.
    # 확인　loss는 한 배치의 평균 손실입니다. Softmax를 먼저 적용하지 않습니다.
    raise NotImplementedError("TODO 20261229-A-05-01 · 손실 계산")
    # TODO 20261229-A-05-02 · 가중치 갱신 [필수]
    # 입력　loss는 현재 배치 손실이고 opt는 AdamW입니다.
    # 할 일　loss의 backward()로 기울기를 계산하고 opt의 step()으로 한 번만 갱신합니다.
    # 　　　위에 있는 zero_grad와 아래 return은 유지하세요.
    # 확인　기울기를 계산한 후에만 가중치를 바꿉니다. 잘못된 순서나 생략은 본 학습 전 간이 검사에서
    # 　　　확인합니다.
    raise NotImplementedError("TODO 20261229-A-05-02 · 가중치 갱신")
    # argmax(1)은 사진마다 가장 큰 점수의 열을 고릅니다. y와 비교해 이번 배치의 정답 개수를 셉니다.
    return loss.item(), int((scores.detach().argmax(1) == y).sum().item())


def summarize(history):
    # 0회는 시작점입니다. 선택할 회차는 학습을 실제 수행한 1회부터입니다.
    base = history[0]
    trained = history[1:]

    # TODO 20261229-A-05-03 · 선택 회차 [필수]
    # 입력　trained에는 1회 이후의 검증 기록이 들어 있습니다.
    # 할 일　trained에서 각 행의 loss를 비교해 최솟값을 가진 행 전체를 best에 저장하세요.
    # 　　　min의 key를 사용하고 0회는 제외합니다.
    # 확인　best는 숫자가 아닌 딕셔너리이고 epoch가 1 이상입니다.
    raise NotImplementedError("TODO 20261229-A-05-03 · 선택 회차")

    # TODO 20261229-A-05-04 · 검증 정확도 차이 [필수]
    # 입력　base와 best의 acc는 0~1 비율입니다.
    # 할 일　best 행의 acc에서 base 행의 acc를 빼고 100을 곱한 값을 gain에 넣으세요.
    # 　　　내려갔을 때도 부호를 그대로 남기세요.
    # 확인　예를 들어 0.2에서 0.5가 되면 +30%p입니다. 하락도 그대로 기록합니다.
    raise NotImplementedError("TODO 20261229-A-05-04 · 검증 정확도 차이")
    print("0회 대비 검증 정확도 변화", round(gain, 2), "%p")

    print("첫 훈련 회차 → 마지막 훈련 회차")
    for key in ("train_loss", "loss"):
        print(key, trained[0][key], "→", trained[-1][key])

    # TODO 20261229-A-05-05 · 일반화 변화 기록 [필수]
    # 입력　마지막 회차와 선택 회차의 loss는 모두 검증 손실입니다.
    # 할 일　trained의 마지막 행에서 loss를 읽고 best의 loss를 빼세요. 그 차이를 gap에
    # 　　　저장합니다.
    # 확인　0보다 크면 최저점 이후 악화됐습니다. 한 번의 변화로 원인을 단정하지 마세요.
    raise NotImplementedError("TODO 20261229-A-05-05 · 일반화 변화 기록")
    print("최저점 이후 검증 손실 차이", gap)

    return best["epoch"], gain


if __name__ == "__main__":
    import sys
    from vision import main

    main(["advanced", *sys.argv[1:]])
