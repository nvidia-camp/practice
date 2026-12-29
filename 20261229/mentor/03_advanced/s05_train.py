"""5교시 · Advanced · 52쪽 실습. 실행 전 guides/05_GPU_학습.md를 읽으세요."""

# 4교시의 모델로 한 배치를 학습한 뒤 회차별 검증 기록으로 성능 변화를 읽습니다.
# engine.train이 배치마다 train_step을 호출하고 전체 훈련 후 summarize에 회차별 기록을 넘깁니다.

import torch
from torch import nn


def train_step(net, opt, x, y):
    # 이전 배치에서 계산한 기울기가 이번 배치에 더해지지 않도록 비웁니다.
    opt.zero_grad(set_to_none=True)
    # 해설 20261229-A-05-01 · 손실 계산 [필수]
    # 이유　현재 가중치로 낸 점수와 정답의 차이를 숫자 하나로 표현해야 역전파를 시작할 수 있습니다.
    # 사용법　scores는 [B,k] 원점수, y는 [B] 정수 클래스 번호입니다. cross_entropy가
    # 　　　로그 확률까지 계산하므로 Softmax를 먼저 적용하지 않습니다.
    # 확인　loss는 한 배치의 평균 손실입니다. Softmax를 먼저 적용하지 않습니다.
    scores = net(x)
    loss = nn.functional.cross_entropy(scores, y)
    # 해설 20261229-A-05-02 · 가중치 갱신 [필수]
    # 이유　이전 기울기를 매번 비우지 않으면 여러 배치의 미분값이 더해져 의도한 업데이트와 달라집니다.
    # 사용법　set_to_none=True로 기울기를 비운 뒤 backward()가 새 기울기를 채우고
    # 　　　step()이 옵티마이저에 등록된 가중치를 변경합니다.
    # 확인　기울기를 계산한 후에만 가중치를 바꿉니다. 잘못된 순서나 생략은 본 학습 전 간이 검사에서
    # 　　　확인합니다.
    loss.backward()
    opt.step()
    # argmax(1)은 사진마다 가장 큰 점수의 열을 고릅니다. y와 비교해 이번 배치의 정답 개수를 셉니다.
    return loss.item(), int((scores.detach().argmax(1) == y).sum().item())


def summarize(history):
    # 0회는 시작점입니다. 선택할 회차는 학습을 실제 수행한 1회부터입니다.
    base = history[0]
    trained = history[1:]

    # 해설 20261229-A-05-03 · 선택 회차 [필수]
    # 이유　학습 전 관찰한 0회를 제외해야 실제로 저장한 체크포인트 중에서 회차를 선택할 수 있습니다.
    # 사용법　min의 key에 한 행을 받아 검증 loss를 돌려주는 함수를 넘깁니다. 결과는 epoch와
    # 　　　acc까지 보존된 행 전체입니다.
    # 확인　best는 숫자가 아닌 딕셔너리이고 epoch가 1 이상입니다.
    best = min(trained, key=lambda row: row["loss"])

    # 해설 20261229-A-05-04 · 검증 정확도 차이 [필수]
    # 이유　같은 검증 사진에서 훈련으로 얼마나 더 맞혔는지 학습 전과 비교합니다.
    # 사용법　acc는 0~1의 비율입니다. 두 비율의 차이에 100을 곱해 퍼센트포인트로 바꿉니다. 시작값으로
    # 　　　나누지 않습니다.
    # 확인　예를 들어 0.2에서 0.5가 되면 +30%p입니다. 하락도 그대로 기록합니다.
    gain = (best["acc"] - base["acc"]) * 100
    print("0회 대비 검증 정확도 변화", round(gain, 2), "%p")

    print("첫 훈련 회차 → 마지막 훈련 회차")
    for key in ("train_loss", "loss"):
        print(key, trained[0][key], "→", trained[-1][key])

    # 해설 20261229-A-05-05 · 일반화 변화 기록 [필수]
    # 이유　최저점 이후 마지막까지 검증 손실이 얼마나 커졌는지 확인합니다.
    # 사용법　인덱스 −1은 마지막 행입니다. 같은 검증 집합의 두 회차를 비교하므로 학습 중의
    # 　　　train_loss는 이 계산에 쓰지 않습니다.
    # 확인　0보다 크면 최저점 이후 악화됐습니다. 한 번의 변화로 원인을 단정하지 마세요.
    gap = trained[-1]["loss"] - best["loss"]
    print("최저점 이후 검증 손실 차이", gap)

    return best["epoch"], gain


if __name__ == "__main__":
    import sys
    from vision import main

    main(["advanced", *sys.argv[1:]])
