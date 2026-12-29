"""7교시 · Intermediate · 71쪽 실습. 실행 전 guides/07_미세조정.md를 읽으세요."""

# 분류기만 열어 둔 상태에서 조정 범위를 넓힙니다. 매 실험은 같은 사전학습 상태에서 시작합니다.
# engine.train이 동결 후 open_blocks와 set_training을 호출하고, 그 결과를 fine_optimizer에 전달합니다.

import torch
from torch import nn


def open_blocks(net, mode):
    # 해설 20261229-I-07-01 · 두 묶음 열기 [필수]
    # 이유　마지막 두 묶음에 학습 범위를 넓혀 분류기만 조정한 모델과 비교합니다.
    # 사용법　두 묶음의 모든 파라미터가 기울기를 받습니다. 나머지 본체는 앞서 전체를 닫았을 때의 상태를
    # 　　　유지합니다.
    # 확인　10종이면 10,498,570개가 학습 대상입니다.
    net.layer3.requires_grad_(True)
    net.layer4.requires_grad_(True)


def set_training(net, mode):
    # 검증이 eval로 끝나므로 각 훈련 회차가 시작될 때 다시 설정합니다.
    net.eval()
    net.fc.train()

    # 해설 20261229-I-07-02 · 정규화 통계 조정 [필수]
    # 이유　동결한 층의 누적 통계가 훈련 사진에 따라 바뀌면 본체까지 달라져 비교 조건이 깨집니다.
    # 사용법　net.eval()로 모든 층을 평가 모드에 둔 뒤 학습할 묶음만 train()으로 돌립니다.
    # 　　　train()은 해당 모듈 아래의 하위 층에도 적용됩니다.
    # 확인　고정한 블록의 running_mean은 그대로입니다.
    if mode == "two":
        net.layer3.train()
        net.layer4.train()


def fine_optimizer(net):
    body = [
        p
        for n, p in net.named_parameters()
        if p.requires_grad and not n.startswith("fc.")
    ]
    # 해설 20261229-I-07-03 · 기존 층과 새 층의 학습률 분리 [필수]
    # 이유　사전학습한 특징은 천천히 바꾸고 처음부터 학습하는 분류기는 더 빠르게 조정합니다.
    # 사용법　AdamW에 넘기는 params는 실제로 갱신할 객체들입니다. lr는 한 번에 움직일 크기를 정하는
    # 　　　학습률로 본체는 분류기의 1/10입니다.
    # 확인　두 그룹에서 본체의 학습률은 새 층의 1/10입니다.
    groups = [{"params": body, "lr": 1e-4}, {"params": net.fc.parameters(), "lr": 1e-3}]
    return torch.optim.AdamW(groups)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["two", *sys.argv[1:]])
