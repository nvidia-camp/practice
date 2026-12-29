"""7교시 · basic · 71쪽 실습. 실행 전 guides/07_미세조정.md를 읽으세요."""

# 분류기만 열어 둔 상태에서 조정 범위를 넓힙니다. 매 실험은 같은 사전학습 상태에서 시작합니다.
# engine.train이 동결 후 open_blocks와 set_training을 호출하고, 그 결과를 fine_optimizer에 전달합니다.

import torch
from torch import nn


def open_blocks(net, mode):
    # 해설 20261229-B-07-01 · 마지막 블록 묶음 열기 [필수]
    # 이유　분류기에 가장 가까운 특징을 추가로 조정했을 때의 효과를 봅니다.
    # 사용법　layer4는 잔차 블록의 마지막 묶음입니다. requires_grad_(True)가 그 안의 모든
    # 　　　하위 모듈로 적용됩니다.
    # 확인　10종이면 last의 학습 파라미터는 8,398,858개입니다.
    net.layer4.requires_grad_(True)


def set_training(net, mode):
    # 검증이 eval로 끝나므로 각 훈련 회차가 시작될 때 다시 설정합니다.
    net.eval()
    net.fc.train()

    if mode == "last":
        net.layer4.train()


def fine_optimizer(net):
    body = [
        p
        for n, p in net.named_parameters()
        if p.requires_grad and not n.startswith("fc.")
    ]
    # 해설 20261229-B-07-02 · 기존 층과 새 층의 학습률 분리 [필수]
    # 이유　사전학습한 특징은 천천히 바꾸고 처음부터 학습하는 분류기는 더 빠르게 조정합니다.
    # 사용법　AdamW에 넘기는 params는 실제로 갱신할 객체들입니다. lr는 한 번에 움직일 크기를 정하는
    # 　　　학습률로 본체는 분류기의 1/10입니다.
    # 확인　두 그룹에서 본체의 학습률은 새 층의 1/10입니다.
    groups = [{"params": body, "lr": 1e-4}, {"params": net.fc.parameters(), "lr": 1e-3}]
    return torch.optim.AdamW(groups)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["last", *sys.argv[1:]])
