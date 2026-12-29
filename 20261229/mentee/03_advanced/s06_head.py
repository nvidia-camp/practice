"""6교시 · Advanced · 61쪽 실습. 실행 전 guides/06_전이학습.md를 읽으세요."""

# 새 분류기를 연결한 뒤 본체를 동결합니다. 가중치와 정규화 통계가 함께 고정되는지 봅니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn


def replace_head(net, k):
    # TODO 20261229-A-06-01 · 새 분류기 연결 [필수]
    # 입력　기존 net.fc는 ImageNet 분류기이고 k는 현재 자료의 클래스 수입니다.
    # 할 일　교체 전 net.fc.in_features를 width에 담고, 입력 width와 출력 k를 받는
    # 　　　새 nn.Linear를 net.fc에 등록하세요.
    # 확인　10종이면 가중치 512×10과 편향 10개입니다.
    raise NotImplementedError("TODO 20261229-A-06-01 · 새 분류기 연결")
    print("분류기", width, "→", k, "파라미터", (width + 1) * k)


def freeze(net):
    # TODO 20261229-A-06-02 · 분류기만 열기 [필수]
    # 입력　net은 출력층 교체를 마친 ResNet18입니다.
    # 할 일　net 전체의 requires_grad_에 False를 적용한 다음 새 net.fc만 True로
    # 　　　여세요. 이미 제공된 eval과 train 호출은 유지합니다.
    # 확인　fc.weight와 fc.bias만 기울기를 계산합니다.
    raise NotImplementedError("TODO 20261229-A-06-02 · 분류기만 열기")
    # 동결한 본체의 누적 평균을 유지하고 새 분류기만 훈련 모드로 둡니다.
    net.eval()
    net.fc.train()

    # TODO 20261229-A-06-03 · 대상 이름 검산 [필수]
    # 입력　net.named_parameters()는 이름과 텐서를 한 쌍씩 줍니다.
    # 할 일　net.named_parameters()의 이름과 텐서 쌍을 순회하세요. requires_grad가
    # 　　　True인 텐서의 이름만 모아 집합 names를 만드세요.
    # 확인　두 이름만 남아야 합니다. train 상태는 별도로 확인합니다.
    raise NotImplementedError("TODO 20261229-A-06-03 · 대상 이름 검산")
    assert names == {"fc.weight", "fc.bias"}
    print(sorted(names), "본체 BN / fc 모드", net.bn1.training, net.fc.training)


def check_optimizer(net, opt):
    trainable = [p for p in net.parameters() if p.requires_grad]
    registered = [p for g in opt.param_groups for p in g["params"]]

    # TODO 20261229-A-06-04 · 실제 갱신 대상 비교 [필수]
    # 입력　두 목록의 원소는 텐서입니다. 값 대신 id(p)로 같은 객체인지 확인합니다.
    # 할 일　각 텐서에 파이썬 id()를 적용하세요. trainable의 결과는 집합 expected에,
    # 　　　registered의 결과는 중복을 유지하는 리스트 actual에 담습니다.
    # 확인　두 ID 집합이 같고 actual의 길이는 중복을 뺀 뒤에도 유지돼야 합니다.
    raise NotImplementedError("TODO 20261229-A-06-04 · 실제 갱신 대상 비교")

    assert expected == set(actual) and len(actual) == len(set(actual))
    print("옵티마이저 대조 완료", len(actual), "개 텐서")


if __name__ == "__main__":
    import sys
    from vision import main

    main(["head", *sys.argv[1:]])
