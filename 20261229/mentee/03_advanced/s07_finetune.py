"""7교시 · Advanced · 71쪽 실습. 실행 전 guides/07_미세조정.md를 읽으세요."""

# 분류기만 열어 둔 상태에서 조정 범위를 넓힙니다. 매 실험은 같은 사전학습 상태에서 시작합니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn


def open_blocks(net, mode):
    # TODO 20261229-A-07-01 · 부분 조정과 전체 조정 [필수]
    # 입력　mode는 last 또는 all입니다. 시작 상태는 fc만 열려 있습니다.
    # 할 일　mode가 last이면 net.layer4만, all이면 net 전체의 requires_grad_를
    # 　　　True로 바꾸세요. 두 조건을 나누고 fc는 계속 열어 둡니다.
    # 확인　10종 기준 last는 8,398,858개, all은 11,181,642개입니다.
    raise NotImplementedError("TODO 20261229-A-07-01 · 부분 조정과 전체 조정")


def set_training(net, mode):
    # 검증이 eval로 끝나므로 각 훈련 회차가 시작될 때 다시 설정합니다.
    net.eval()
    net.fc.train()

    # TODO 20261229-A-07-02 · 정규화 통계 조정 [필수]
    # 입력　본체는 eval, fc는 train 상태입니다.
    # 할 일　mode가 last이면 net.layer4에만 train()을 호출하세요. all이면 net 전체에
    # 　　　train()을 호출하세요.
    # 확인　고정한 블록의 running_mean은 그대로입니다.
    raise NotImplementedError("TODO 20261229-A-07-02 · 정규화 통계 조정")


def fine_optimizer(net):
    body = [
        p
        for n, p in net.named_parameters()
        if p.requires_grad and not n.startswith("fc.")
    ]
    # TODO 20261229-A-07-03 · 기존 층과 새 층의 학습률 분리 [필수]
    # 입력　body는 열어 둔 본체 파라미터이고 net.fc.parameters()는 새 선형층입니다.
    # 할 일　groups를 딕셔너리 두 개의 리스트로 만드세요. 첫 항목은 body와 1e-4, 둘째는
    # 　　　net.fc.parameters()와 1e-3을 각각 params와 lr 키에 넣습니다.
    # 확인　두 그룹에서 본체의 학습률은 새 층의 1/10입니다.
    raise NotImplementedError("TODO 20261229-A-07-03 · 기존 층과 새 층의 학습률 분리")
    return torch.optim.AdamW(groups)


def audit_update(diff, mode):
    # TODO 20261229-A-07-04 · 동결한 구간 검사 [필수]
    # 입력　diff에는 첫 갱신의 conv1, layer4, fc 최대 절대 변화량이 있습니다.
    # 할 일　diff에서 conv1의 변화량은 last일 때 0, all일 때 양수인지 assert로
    # 　　　검사하세요. 두 모드 모두 layer4와 fc의 변화량이 양수인지 확인하세요.
    # 확인　측정한 세 가중치 중 last에서는 conv1만 고정되고 all에서는 세 항목이 모두 바뀝니다.
    raise NotImplementedError("TODO 20261229-A-07-04 · 동결한 구간 검사")


if __name__ == "__main__":
    import sys
    from vision import main

    # 이 파일을 직접 실행하면 last 한 번입니다. 끝난 뒤 터미널에서 python vision.py all도 실행하세요.
    main(["last", *sys.argv[1:]])
