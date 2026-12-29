"""8교시 · basic · 79쪽 실습. 실행 전 guides/08_복원과_평가.md를 읽으세요."""

# 검증값으로 후보를 고르고, 복원한 모델이 검증 예측을 재현한 다음 시험 결과를 읽습니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn


def check_reload(z, saved):
    # TODO 20261229-B-08-01 · 시험 전 복원 대조 [필수]
    # 입력　z는 CPU에서 다시 계산한 검증 점수, saved는 선택 회차의 검증 점수입니다.
    # 할 일　z와 saved의 각 행에서 가장 큰 점수의 열 번호를 argmax(dim=1)로 구하세요. 두
    # 　　　번호 벡터를 torch.equal로 비교한 결과를 same에 저장합니다.
    # 확인　same은 True여야 합니다. 이어지는 점수 허용 오차 검사도 통과해야 합니다.
    raise NotImplementedError("TODO 20261229-B-08-01 · 시험 전 복원 대조")
    if not same:
        raise ValueError("검증 예측 불일치. 클래스 순서와 입력 변환을 확인하세요.")
    torch.testing.assert_close(z, saved, atol=1e-4, rtol=1e-4)


def analyze(cm):
    # 행은 실제 클래스, 열은 예측 클래스입니다.
    # TODO 20261229-B-08-02 · 정답 수 [필수]
    # 입력　cm은 정수 혼동행렬입니다. 대각선만 정답입니다.
    # 할 일　cm.diagonal()에서 실제와 예측이 같은 칸만 뽑아 합산하세요. item()으로 파이썬 정수
    # 　　　correct를 만드세요.
    # 확인　[[3,1],[2,4]]에서는 correct가 정수 7이어야 합니다.
    raise NotImplementedError("TODO 20261229-B-08-02 · 정답 수")

    precision = cm.diagonal() / cm.sum(0).clamp_min(1)
    recall = cm.diagonal() / cm.sum(1).clamp_min(1)

    return correct, precision, recall


def pick(rows):
    return sorted(rows, key=lambda r: (-r["val_f1"], r["val_loss"]))[0]


if __name__ == "__main__":
    import sys
    from vision import main

    # 여기서는 검증표까지만 만듭니다. 채택한 이름을 확인한 뒤 안내된 시험 명령을 한 번 실행하세요.
    main(["compare", *sys.argv[1:]])
