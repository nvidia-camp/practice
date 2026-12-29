"""6교시 · Advanced · 61쪽 실습. 실행 전 guides/06_전이학습.md를 읽으세요."""

# 새 분류기를 연결한 뒤 본체를 동결합니다. 가중치와 정규화 통계가 함께 고정되는지 봅니다.
# support.new_model이 replace_head를 호출합니다. 이후 engine.train이 freeze, 옵티마이저 생성, check_optimizer 순으로 진행합니다.

import torch
from torch import nn


def replace_head(net, k):
    # 해설 20261229-A-06-01 · 새 분류기 연결 [필수]
    # 이유　ImageNet의 기존 마지막 층은 원래 정답 종류를 구분합니다. 본체의 특징을 유지하면서 우리
    # 　　　폴더의 클래스 수에 맞춰야 합니다.
    # 사용법　in_features는 사진 한 장당 특징 512개입니다. out_features에 k를
    # 　　　전달합니다. 먼저 width를 읽고 새 층을 만든 뒤 옵티마이저를 만듭니다.
    # 확인　10종이면 가중치 512×10과 편향 10개입니다.
    width = net.fc.in_features
    net.fc = nn.Linear(width, k)
    print("분류기", width, "→", k, "파라미터", (width + 1) * k)


def freeze(net):
    # 해설 20261229-A-06-02 · 분류기만 열기 [필수]
    # 이유　처음에는 본체가 추출한 특징을 새 분류기만으로 얼마나 잘 활용하는지 측정합니다.
    # 사용법　끝의 밑줄은 객체를 직접 바꾼다는 뜻입니다. 전체를 닫고 fc만 다시 열어야 두 파라미터 텐서에만
    # 　　　기울기가 생깁니다.
    # 확인　fc.weight와 fc.bias만 기울기를 계산합니다.
    net.requires_grad_(False)
    net.fc.requires_grad_(True)
    # 동결한 본체의 누적 평균을 유지하고 새 분류기만 훈련 모드로 둡니다.
    net.eval()
    net.fc.train()

    # 해설 20261229-A-06-03 · 대상 이름 검산 [필수]
    # 이유　동결 직후 갱신 대상이 두 텐서만 남았는지 이름으로 추적합니다.
    # 사용법　named_parameters()는 문자열 이름과 파라미터 객체를 줍니다. 조건은 객체의
    # 　　　requires_grad로 검사하고 결과에는 이름만 넣습니다.
    # 확인　두 이름만 남아야 합니다. train 상태는 별도로 확인합니다.
    names = {n for n, p in net.named_parameters() if p.requires_grad}
    assert names == {"fc.weight", "fc.bias"}
    print(sorted(names), "본체 BN / fc 모드", net.bn1.training, net.fc.training)


def check_optimizer(net, opt):
    trainable = [p for p in net.parameters() if p.requires_grad]
    registered = [p for g in opt.param_groups for p in g["params"]]

    # 해설 20261229-A-06-04 · 실제 갱신 대상 비교 [필수]
    # 이유　이름이나 모양이 같아도 분류기를 교체하면 객체는 달라집니다. 실제 옵티마이저가 새 객체를 가리키는지
    # 　　　확인합니다.
    # 사용법　expected는 학습 가능한 객체 ID의 집합입니다. actual은 등록 목록으로 유지한 뒤 집합
    # 　　　일치와 길이를 각각 검사합니다.
    # 확인　두 ID 집합이 같고 actual의 길이는 중복을 뺀 뒤에도 유지돼야 합니다.
    expected = {id(p) for p in trainable}
    actual = [id(p) for p in registered]

    assert expected == set(actual) and len(actual) == len(set(actual))
    print("옵티마이저 대조 완료", len(actual), "개 텐서")


if __name__ == "__main__":
    import sys
    from vision import main

    main(["head", *sys.argv[1:]])
