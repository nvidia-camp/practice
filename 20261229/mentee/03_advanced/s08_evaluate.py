"""8교시 · Advanced · 79쪽 실습. 실행 전 guides/08_복원과_평가.md를 읽으세요."""

# 검증값으로 후보를 고르고, 복원한 모델이 검증 예측을 재현한 다음 시험 결과를 읽습니다.
# 각 TODO의 주석은 남겨 두고, 바로 아래 raise 한 줄을 같은 들여쓰기의 코드로 바꾸세요.

import torch
from torch import nn


def check_reload(z, saved):
    # TODO 20261229-A-08-01 · 시험 전 복원 대조 [필수]
    # 입력　z는 CPU에서 다시 계산한 검증 점수, saved는 선택 회차의 검증 점수입니다.
    # 할 일　z와 saved의 각 행에서 가장 큰 점수의 열 번호를 argmax(dim=1)로 구하세요. 두
    # 　　　번호 벡터를 torch.equal로 비교한 결과를 same에 저장합니다.
    # 확인　same은 True여야 합니다. 이어지는 점수 허용 오차 검사도 통과해야 합니다.
    raise NotImplementedError("TODO 20261229-A-08-01 · 시험 전 복원 대조")
    if not same:
        raise ValueError("검증 예측 불일치. 클래스 순서와 입력 변환을 확인하세요.")
    torch.testing.assert_close(z, saved, atol=1e-4, rtol=1e-4)


def analyze(cm):
    # 행은 실제 클래스, 열은 예측 클래스입니다.
    # TODO 20261229-A-08-02 · 정답 수 [필수]
    # 입력　cm은 정수 혼동행렬입니다. 대각선만 정답입니다.
    # 할 일　cm.diagonal()에서 실제와 예측이 같은 칸만 뽑아 합산하세요. item()으로 파이썬 정수
    # 　　　correct를 만드세요.
    # 확인　[[3,1],[2,4]]에서는 correct가 정수 7이어야 합니다.
    raise NotImplementedError("TODO 20261229-A-08-02 · 정답 수")

    # TODO 20261229-A-08-03 · 정밀도와 재현율 [필수]
    # 입력　cm.diagonal()은 클래스별 정답 수입니다.
    # 할 일　두 계산 모두 대각선의 정답 수를 분자로 쓰세요. 열 합으로 나눠 precision에, 행 합으로
    # 　　　나눠 recall에 저장합니다. 두 분모에 clamp_min(1)을 적용하세요.
    # 확인　두 행이 [3,1]과 [2,4]라면 첫 종류의 정밀도는 3/5, 재현율은 3/4입니다.
    raise NotImplementedError("TODO 20261229-A-08-03 · 정밀도와 재현율")

    return correct, precision, recall


def pick(rows):
    # TODO 20261229-A-08-04 · 최종 채택 [필수]
    # 입력　각 행에는 선택 회차의 val_f1, val_loss, 비용이 있습니다. 시험 결과는 없습니다.
    # 할 일　rows를 검증 val_f1 내림차순, 동점은 val_loss 오름차순으로 정렬하세요. 두 값이
    # 　　　같으면 먼저 들어온 행을 유지하고 첫 행 전체를 반환합니다.
    # 확인　최고 점수가 같으면 손실이 작은 실험이 선택됩니다. 두 값이 모두 같으면 입력 순서를 유지합니다.
    raise NotImplementedError("TODO 20261229-A-08-04 · 최종 채택")


if __name__ == "__main__":
    import sys
    from vision import main

    # 여기서는 검증표까지만 만듭니다. 채택한 이름을 확인한 뒤 안내된 시험 명령을 한 번 실행하세요.
    main(["compare", *sys.argv[1:]])
