"""7교시 · Intermediate · 71쪽 실습. 실행 전 guides/07_미세조정.md를 읽으세요."""

# 분류기만 열어 둔 상태에서 조정 범위를 넓힙니다. 매 실험은 같은 사전학습 상태에서 시작합니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn


def open_blocks(net, mode):
    # TODO 20261229-I-07-01 · 두 묶음 열기 [필수]
    # 입력　먼저 fc만 학습 가능하게 설정했습니다.
    # 할 일　net.layer3와 net.layer4에 각각 requires_grad_(True)를 적용하세요.
    # 　　　fc는 이미 열려 있으니 그대로 둡니다.
    # 확인　10종이면 10,498,570개가 학습 대상입니다.
    raise NotImplementedError("TODO 20261229-I-07-01 · 두 묶음 열기")


def set_training(net, mode):
    # 검증이 eval로 끝나므로 각 훈련 회차가 시작될 때 다시 설정합니다.
    net.eval()
    net.fc.train()

    # TODO 20261229-I-07-02 · 정규화 통계 조정 [필수]
    # 입력　본체는 eval, fc는 train 상태입니다.
    # 할 일　mode가 two일 때 net.layer3과 net.layer4에 각각 train()을 호출하세요.
    # 　　　나머지 본체는 eval 상태로 유지합니다.
    # 확인　고정한 블록의 running_mean은 그대로입니다.
    raise NotImplementedError("TODO 20261229-I-07-02 · 정규화 통계 조정")


def fine_optimizer(net):
    body = [
        p
        for n, p in net.named_parameters()
        if p.requires_grad and not n.startswith("fc.")
    ]
    # TODO 20261229-I-07-03 · 기존 층과 새 층의 학습률 분리 [필수]
    # 입력　body는 열어 둔 본체 파라미터이고 net.fc.parameters()는 새 선형층입니다.
    # 할 일　groups를 딕셔너리 두 개의 리스트로 만드세요. 첫 항목은 body와 1e-4, 둘째는
    # 　　　net.fc.parameters()와 1e-3을 각각 params와 lr 키에 넣습니다.
    # 확인　두 그룹에서 본체의 학습률은 새 층의 1/10입니다.
    raise NotImplementedError("TODO 20261229-I-07-03 · 기존 층과 새 층의 학습률 분리")
    return torch.optim.AdamW(groups)


if __name__ == "__main__":
    import sys
    from vision import main

    main(["two", *sys.argv[1:]])
