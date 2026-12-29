"""7교시 · Advanced · 71쪽 실습. 실행 전 guides/07_미세조정.md를 읽으세요."""

# 분류기만 열어 둔 상태에서 조정 범위를 넓힙니다. 매 실험은 같은 사전학습 상태에서 시작합니다.
# engine.train이 동결 후 open_blocks와 set_training을 호출하고, 그 결과를 fine_optimizer에 전달합니다.

import torch
from torch import nn


def open_blocks(net, mode):
    # 해설 20261229-A-07-01 · 부분 조정과 전체 조정 [필수]
    # 이유　같은 사전학습 상태에서 갱신 범위만 달리해야 마지막 묶음과 전체 미세조정의 차이를 해석할 수
    # 　　　있습니다.
    # 사용법　last는 layer4와 이미 열린 fc를 학습합니다. all은 첫 conv1부터 fc까지 기울기를
    # 　　　계산합니다.
    # 확인　10종 기준 last는 8,398,858개, all은 11,181,642개입니다.
    if mode == "last":
        net.layer4.requires_grad_(True)
    elif mode == "all":
        net.requires_grad_(True)


def set_training(net, mode):
    # 검증이 eval로 끝나므로 각 훈련 회차가 시작될 때 다시 설정합니다.
    net.eval()
    net.fc.train()

    # 해설 20261229-A-07-02 · 정규화 통계 조정 [필수]
    # 이유　동결한 층의 누적 통계가 훈련 사진에 따라 바뀌면 본체까지 달라져 비교 조건이 깨집니다.
    # 사용법　net.eval()로 모든 층을 평가 모드에 둔 뒤 학습할 묶음만 train()으로 돌립니다.
    # 　　　train()은 해당 모듈 아래의 하위 층에도 적용됩니다.
    # 확인　고정한 블록의 running_mean은 그대로입니다.
    if mode == "last":
        net.layer4.train()
    elif mode == "all":
        net.train()


def fine_optimizer(net):
    body = [
        p
        for n, p in net.named_parameters()
        if p.requires_grad and not n.startswith("fc.")
    ]
    # 해설 20261229-A-07-03 · 기존 층과 새 층의 학습률 분리 [필수]
    # 이유　사전학습한 특징은 천천히 바꾸고 처음부터 학습하는 분류기는 더 빠르게 조정합니다.
    # 사용법　AdamW에 넘기는 params는 실제로 갱신할 객체들입니다. lr는 한 번에 움직일 크기를 정하는
    # 　　　학습률로 본체는 분류기의 1/10입니다.
    # 확인　두 그룹에서 본체의 학습률은 새 층의 1/10입니다.
    groups = [{"params": body, "lr": 1e-4}, {"params": net.fc.parameters(), "lr": 1e-3}]
    return torch.optim.AdamW(groups)


def audit_update(diff, mode):
    # 해설 20261229-A-07-04 · 동결한 구간 검사 [필수]
    # 이유　설정이 맞아도 기울기나 옵티마이저 등록이 누락되면 실제로 값이 바뀌지 않을 수 있습니다.
    # 사용법　diff의 각 값은 첫 배치 갱신 전후 원소별 절댓값 차이 중 가장 큰 값입니다. 0은 측정한
    # 　　　텐서에 변화가 없다는 뜻입니다.
    # 확인　측정한 세 가중치 중 last에서는 conv1만 고정되고 all에서는 세 항목이 모두 바뀝니다.
    if mode == "last":
        assert diff["conv1"] == 0
    elif mode == "all":
        assert diff["conv1"] > 0
    assert diff["layer4"] > 0 and diff["fc"] > 0


if __name__ == "__main__":
    import sys
    from vision import main

    # 이 파일을 직접 실행하면 last 한 번입니다. 끝난 뒤 터미널에서 python vision.py all도 실행하세요.
    main(["last", *sys.argv[1:]])
