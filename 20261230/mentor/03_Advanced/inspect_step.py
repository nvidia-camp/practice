# 1~4교시 · 입력 창과 모델 내부 계산 관찰  |  강사 · Advanced
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentor/03_Advanced"
# 아래에서 지금 진행하는 교시만 실행하세요. 1~2교시는 inspect_step.py가 sequence.py를 불러옵니다.
# [1교시] 28일 입력과 다음 날 정답  |  sequence.py · inspect_step.py
# python inspect_step.py transformer
# 첫 검증 정답 날짜 2015-01-01을 확인하세요. 뒤 교시의 미완성 연산은 건너뛸 수 있습니다.
# python test_work.py 1
# [2교시] RNN의 마지막 상태  |  inspect_step.py
# python inspect_step.py rnn
# python test_work.py 2
# [3교시] RNN·LSTM 비교  |  sequence.py · inspect_step.py
# python inspect_step.py lstm
# python sequence.py --models rnn lstm --out run3
# python test_work.py 3
# [4교시] Transformer 포함 세 모델 비교  |  inspect_step.py
# python inspect_step.py transformer
# python sequence.py --out run4
# python test_work.py 4
# 학습은 교시별로 한 번만 진행하세요. 다시 학습할 때는 새 폴더명을 학습·검사·최종 평가의 --out에 똑같이 씁니다.

"""1교시 표본 검사와 2~4교시 순환층·어텐션 관찰을 한 명령으로 실행합니다."""
from lab import Need

import argparse
import datetime as dt
import torch
from torch.nn import functional as F
from lab import remaining, require, save_result
from sequence import ROOT, KINDS, features, read_series, windows, restore, N

def audit_input(dates, raw, X, y):
    cut = dates.index(dt.date(2015,1,1))
    # 해설 20261230-A-01-04 · 검증 경계에서 누수 확인하기 [필수]
    # cut은 2015년 첫날의 원본 인덱스입니다. 해당 날짜가 정답이 되는 창 번호 first를 찾으세요.
    # dates에서 첫 입력일 start와 정답일 target을 꺼냅니다. 아래 검사를 통과하고 12월 자료를 쓴 이유를 설명하세요.
    # 창 i의 정답 인덱스는 i+N입니다. 따라서 cut에서 N을 빼야 표본 번호가 됩니다.
    # 이전 28일은 예측 당시 이미 관측됐습니다. 정답 날짜를 기준으로 나누면 경계의 과거 자료도 이용할 수 있습니다.
    # BEGIN 20261230-A-01-04
    first = cut - N
    start = dates[first]
    target = dates[first + N]
    # END 20261230-A-01-04
    assert start == dt.date(2014,12,4) and target == dt.date(2015,1,1), "첫 검증 창과 정답 경계를 확인하세요."
    assert tuple(X.shape)==(4355,28,3) and tuple(y.shape)==(4355,), "표본 수, 시간 축, 특성 축을 확인하세요."
    # 해설 20261230-A-01-05 · 정답 정렬 자동 검사하기 [필수]
    # y와 raw에서 최초 28일을 제외한 나머지를 원소별로 비교하세요. 하나라도 다르면 AssertionError를 발생시키세요.
    # 한 칸 이동한 잘못된 정답도 검출해야 합니다. 숫자 한 개만 비교하지 마세요.
    # torch.equal은 모양과 모든 원소를 비교합니다. 원본의 일부를 그대로 사용하므로 오차 허용이 필요 없습니다.
    # BEGIN 20261230-A-01-05
    assert torch.equal(y,raw[N:]), "입력의 끝 다음 날이 정답이어야 합니다."
    # END 20261230-A-01-05
    assert torch.allclose(X[0,0,1:],X[0,7,1:],atol=1e-6), "일주일 뒤에도 요일 좌표는 같습니다."
    print("첫 표본",dates[0],dates[27],"→",dates[28],round(y[0].item(),3),"GWh")
    print("전체",X.shape,y.shape,"첫 검증",start,dates[cut-1],"→",target)
    print("일주일 간격의 두 행",X[0,[0,7]])
    save_result("window",dict(samples=len(X),first_target=str(dates[N]),validation_start=str(start),target=str(target)))

@torch.no_grad()
def probe(kind, net, x):
    # 훈련 루프에서도 호출됩니다. Dropout을 끄고 계산을 마친 뒤 원래 모드를 복구합니다.
    was_training=net.training
    net.eval()
    count = sum(p.numel() for p in net.parameters() if p.requires_grad)
    assert count == {"rnn":1217,"lstm":4769,"transformer":9601}[kind], "은닉 차원, 편향과 회귀층까지 확인하세요."
    if kind=="rnn":
        h, state = net.body(x)
        # 해설 20261230-A-02-01 · 마지막 은닉상태 선택하기 [필수]
        # h는 [B, 28, 32]입니다. 각 표본의 시간축에서 마지막 위치만 골라 last에 담으세요.
        # 배치와 특성 축을 유지합니다. [16, 32]인지 확인하고 단방향 모델의 state 첫 층과 비교하세요.
        # 두 번째 인덱스가 시간입니다. -1로 마지막 위치만 고르면 시간 축만 사라집니다.
        # 첫 축을 잘못 고르면 마지막 표본의 모든 날짜가 남습니다. 아래 assert_close가 이 실수를 잡습니다.
        # BEGIN 20261230-A-02-01
        last = h[:, -1, :]
        # END 20261230-A-02-01
        torch.testing.assert_close(last,state[0])
        # 첫날만 검산합니다. 입력 행렬과 순환 행렬은 모양도 역할도 다릅니다.
        r = net.body
        h0 = x.new_zeros((len(x), r.hidden_size))
        # 해설 20261230-A-02-02 · 첫 시점의 입력 항 구하기 [필수]
        # 배치 x에서 첫날의 특성만 선택하세요. r의 0층 입력 가중치와 입력 편향을 적용해 now에 저장하세요.
        # [B, 3]을 [B, 32]로 바꿉니다. F.linear는 가중치를 내부에서 전치합니다.
        # weight_ih_l0의 모양은 [32, 3]입니다. F.linear에 저장된 행렬을 그대로 넘기면 입력과 전치 가중치의 곱에 편향이 더해집니다.
        # BEGIN 20261230-A-02-02
        now = F.linear(x[:,0,:], r.weight_ih_l0, r.bias_ih_l0)
        # END 20261230-A-02-02
        # 해설 20261230-A-02-03 · 순환 항과 편향 분리하기 [필수]
        # 영벡터 h0에 0층 순환 가중치와 순환 편향을 적용한 결과를 past에 담으세요.
        # 모양은 [B, 32]입니다. h0가 0이어도 어떤 항이 남는지 확인하세요.
        # 순환 행렬은 [32, 32]입니다. 영벡터와의 곱은 0이지만 bias_hh_l0는 남습니다. 입력 편향만 넣으면 첫날부터 차이가 납니다.
        # BEGIN 20261230-A-02-03
        past = F.linear(h0, r.weight_hh_l0, r.bias_hh_l0)
        # END 20261230-A-02-03
        # 해설 20261230-A-02-04 · RNN 한 시점 재현하기 [필수]
        # now와 past를 더한 뒤 기본 RNN의 비선형 함수를 적용해 first를 만드세요.
        # 첫날 출력 [B, 32]와의 오차가 아래 허용 범위 안이어야 합니다.
        # 기본 nn.RNN은 두 선형 항을 합친 뒤 tanh를 한 번 적용합니다. 각각에 적용한 뒤 더하면 다른 함수입니다.
        # BEGIN 20261230-A-02-04
        first = torch.tanh(now + past)
        # END 20261230-A-02-04
        torch.testing.assert_close(first,h[:,0,:],rtol=1e-4,atol=2e-5)
        print("RNN 전체·최종·마지막",h.shape,state.shape,last.shape)
    elif kind=="lstm":
        r = net.body
        h,(hn,cn)=r(x)
        _,(h1,c1)=r(x[:,:1,:])
        h0=x.new_zeros((len(x),r.hidden_size))
        c0=torch.zeros_like(h0)
        gates = F.linear(x[:,0,:], r.weight_ih_l0, r.bias_ih_l0) + F.linear(h0, r.weight_hh_l0, r.bias_hh_l0)
        # 해설 20261230-A-03-02 · LSTM의 네 묶음 분리하기 [필수]
        # gates는 [B, 128]입니다. 마지막 축을 같은 크기의 네 묶음으로 나눠 i, f, g, o 순서로 받으세요.
        # 각 묶음은 [B, 32]이며 아직 활성화 전입니다.
        # PyTorch LSTM의 순서는 입력, 망각, 후보, 출력입니다. dim=-1로 특성 축만 나눕니다.
        # BEGIN 20261230-A-03-02
        i, f, g, o = gates.chunk(4, dim=-1)
        # END 20261230-A-03-02
        # 해설 20261230-A-03-03 · 셀 상태 갱신하기 [필수]
        # 망각 비율로 c0를 유지한 양과 입력 비율로 새 후보를 반영한 양을 더해 cell을 만드세요.
        # 게이트는 sigmoid, 후보는 tanh를 사용합니다. 같은 위치의 성분끼리 곱하세요.
        # 기억 경로에는 유지와 기록이 더해집니다. c0가 0인 첫 시점에서도 두 항을 구현해야 이후 시점에도 사용할 수 있습니다.
        # BEGIN 20261230-A-03-03
        cell = f.sigmoid()*c0 + i.sigmoid()*g.tanh()
        # END 20261230-A-03-03
        # 해설 20261230-A-03-04 · 바깥으로 전달할 상태 확인하기 [필수]
        # cell을 tanh로 변환하고 출력 게이트의 통과 비율을 곱해 hidden에 담으세요.
        # 첫날만 실행한 PyTorch의 h1과 c1을 각각 대조하세요. 28일을 끝낸 상태와 비교하면 안 됩니다.
        # o의 sigmoid가 출력 비율입니다. 층 축을 제거한 h1[0]과 수동 결과의 [B, 32] 축을 일치시킵니다.
        # BEGIN 20261230-A-03-04
        hidden = o.sigmoid()*cell.tanh()
        # END 20261230-A-03-04
        torch.testing.assert_close(cell,c1[0],rtol=1e-4,atol=2e-5)
        torch.testing.assert_close(hidden,h1[0],rtol=1e-4,atol=2e-5)
        print("LSTM 전체·최종 은닉·셀",h.shape,hn.shape,cn.shape,"첫 시점 검산 완료")
    else:
        z = net.proj(x) + net.pos
        attn = net.body.self_attn
        official, weights = attn(z,z,z,need_weights=True,average_attn_weights=False)
        B, T, H = z.shape
        heads=attn.num_heads
        d = H // heads
        # 해설 20261230-A-04-01 · 세 투영을 한 번에 계산하기 [필수]
        # 위치를 더한 z와 attn에 저장된 입력 투영 가중치·편향을 사용하세요. F.linear로 packed를 만드세요.
        # 시간축은 그대로이며 마지막 축은 Q, K, V를 이어 붙인 3H입니다.
        # 이 구조의 in_proj_weight는 [3H,H]입니다. PyTorch 저장 순서대로 한 번에 투영한 후 세 부분으로 분리합니다.
        # BEGIN 20261230-A-04-01
        packed = F.linear(z,attn.in_proj_weight,attn.in_proj_bias)
        # END 20261230-A-04-01
        # 해설 20261230-A-04-02 · 헤드별 Q·K·V 만들기 [필수]
        # packed의 마지막 축을 3등분하세요. 각 텐서를 [B,T,heads,d]로 바꾸고 시간과 헤드 축을 교환하세요.
        # q, k, v가 각각 [B,4,28,8]이어야 합니다. 표본 축은 이동하지 않습니다.
        # chunk는 세 투영을 분리하고 reshape는 모델 폭 안에 헤드 축을 만듭니다. transpose는 헤드별로 날짜 사이의 행렬곱을 수행할 수 있게 합니다.
        # BEGIN 20261230-A-04-02
        q,k,v = [u.reshape(B,T,heads,d).transpose(1,2) for u in packed.chunk(3,dim=-1)]
        # END 20261230-A-04-02
        # 해설 20261230-A-04-03 · 스케일을 적용한 내적 구하기 [필수]
        # 각 헤드에서 q의 행과 k의 모든 행 사이의 내적을 구하세요. 마지막 두 축만 전치한 키를 사용합니다.
        # 헤드 차원 d의 제곱근으로 나눈 [B,4,28,28] 점수를 scores에 저장합니다.
        # 배치와 헤드 축은 그대로 두고 [T,d]와 [d,T]를 곱합니다. d가 커질 때 내적 크기가 급격히 증가하는 영향을 줄입니다.
        # BEGIN 20261230-A-04-03
        scores = (q @ k.transpose(-2,-1)) / d**0.5
        # END 20261230-A-04-03
        # 해설 20261230-A-04-04 · 질의 행별로 정규화하기 [필수]
        # 각 질의가 28개 키에 줄 가중치를 alpha에 저장하세요. Softmax는 키 위치 축에 적용합니다.
        # 각 행의 합이 1에 가까운지 확인하고 마지막 행의 최댓값 위치를 살펴보세요.
        # 마지막 축이 키 위치입니다. -2를 쓰면 질의끼리 경쟁하게 되어 공식 가중치와 달라집니다.
        # BEGIN 20261230-A-04-04
        alpha = scores.softmax(dim=-1)
        # END 20261230-A-04-04
        # 해설 20261230-A-04-05 · 가중합과 헤드 결합하기 [필수]
        # 가중치와 v를 행렬곱해 [B,heads,T,d]를 얻고 시간 축을 다시 두 번째로 이동하세요.
        # 각 시점의 헤드를 이어 [B,T,H]인 mix를 만듭니다. 아래 출력 투영을 거친 값을 공식 결과와 대조하세요.
        # 헤드를 합치기 전에 축 순서를 복원해야 같은 시점끼리 모입니다. reshape는 전치 뒤 비연속 메모리도 처리합니다.
        # BEGIN 20261230-A-04-05
        mix = (alpha @ v).transpose(1,2).reshape(B,T,H)
        # END 20261230-A-04-05
        manual=attn.out_proj(mix)
        torch.testing.assert_close(alpha,weights,rtol=1e-4,atol=2e-5)
        torch.testing.assert_close(manual,official,rtol=1e-4,atol=2e-5)
        print("Attention",weights.shape,"마지막 질의 행 합",weights[0,:,-1,:].sum(-1))
        print("헤드별 최대 열 · 1부터 시작",weights[0,:,-1,:].argmax(-1)+1)
    out=net(x)
    assert out.shape==(len(x),) and net(x[:1]).shape==(1,), "표본 한 개일 때도 배치 축을 보존하세요."
    print(kind,"출력",out.shape,"파라미터",count)
    net.train(was_training)

def inspect(kind):
    require(1)
    ck=torch.load(ROOT/"weights"/(kind+".pt"),map_location="cpu",weights_only=True)
    dates,raw=read_series()
    inputs=features(dates,raw,ck["mean"],ck["std"])
    X,y=windows(inputs,raw)
    audit_input(dates,raw,X,y)
    hour=KINDS.index(kind)+2
    if any(t["hour"]==hour for t in remaining(hour)):
        print(f"1교시 확인 완료. {hour}교시 빈칸을 채우면 {kind} 연산도 확인합니다.")
        return
    probe(kind,restore(ck),X[:16])

if __name__=="__main__":
    torch.set_num_threads(2)
    p=argparse.ArgumentParser()
    p.add_argument("kind",choices=KINDS)
    inspect(p.parse_args().kind)
