# 1~4교시 · 입력 창과 모델 내부 계산 관찰  |  강사 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentor/02_Intermediate"
# 아래에서 지금 진행하는 교시만 실행하세요. 1~2교시는 inspect_step.py가 sequence.py를 불러옵니다.
# [1교시] 28일 입력과 다음 날 정답  |  sequence.py
# python inspect_step.py lstm
# 첫 검증 정답 날짜 2015-01-01을 확인하세요. 뒤 교시의 미완성 연산은 건너뛸 수 있습니다.
# python test_work.py 1
# [2교시] RNN의 마지막 상태  |  sequence.py · inspect_step.py
# python inspect_step.py rnn
# python test_work.py 2
# [3교시] RNN·LSTM 비교  |  sequence.py
# python inspect_step.py lstm
# python sequence.py --models rnn lstm --out run3
# python test_work.py 3
# [4교시] Transformer 포함 세 모델 비교  |  sequence.py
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
    first = cut - N
    start = dates[first]
    target = dates[first + N]
    assert start == dt.date(2014,12,4) and target == dt.date(2015,1,1), "첫 검증 창과 정답 경계를 확인하세요."
    assert tuple(X.shape)==(4355,28,3) and tuple(y.shape)==(4355,), "표본 수, 시간 축, 특성 축을 확인하세요."
    assert torch.equal(y,raw[N:]), "입력의 끝 다음 날이 정답이어야 합니다."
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
    # 해설 20261230-I-02-02 · 학습 파라미터 수 검산하기 [필수]
    # net의 파라미터 중 학습 가능한 것만 골라 각 텐서의 원소 수를 합산해 정수 count를 만드세요.
    # RNN에서 두 입력 행렬, 두 편향, 회귀층을 손으로 센 결과와 비교하세요. 다른 두 모델에도 동작해야 합니다.
    # parameters()는 모듈에 등록된 텐서를 순회합니다. numel()은 모든 축 크기의 곱입니다.
    # RNN은 32×3 + 32×32 + 64 + 33 = 1,217개입니다. 같은 층을 28번 사용해도 가중치 수는 그대로입니다.
    # BEGIN 20261230-I-02-02
    count = sum(p.numel() for p in net.parameters() if p.requires_grad)
    # END 20261230-I-02-02
    assert count == {"rnn":1217,"lstm":4769,"transformer":9601}[kind], "은닉 차원, 편향과 회귀층까지 확인하세요."
    if kind=="rnn":
        h, state = net.body(x)
        # 해설 20261230-I-02-03 · 마지막 은닉상태 선택하기 [필수]
        # h는 [B, 28, 32]입니다. 각 표본의 시간축에서 마지막 위치만 골라 last에 담으세요.
        # 배치와 특성 축을 유지합니다. [16, 32]인지 확인하고 단방향 모델의 state 첫 층과 비교하세요.
        # 두 번째 인덱스가 시간입니다. -1로 마지막 위치만 고르면 시간 축만 사라집니다.
        # 첫 축을 잘못 고르면 마지막 표본의 모든 날짜가 남습니다. 아래 assert_close가 이 실수를 잡습니다.
        # BEGIN 20261230-I-02-03
        last = h[:, -1, :]
        # END 20261230-I-02-03
        torch.testing.assert_close(last,state[0])
        # 첫날만 검산합니다. 입력 행렬과 순환 행렬은 모양도 역할도 다릅니다.
        r = net.body
        h0 = x.new_zeros((len(x), r.hidden_size))
        now = F.linear(x[:,0,:], r.weight_ih_l0, r.bias_ih_l0)
        past = F.linear(h0, r.weight_hh_l0, r.bias_hh_l0)
        first = torch.tanh(now + past)
        torch.testing.assert_close(first,h[:,0,:],rtol=1e-4,atol=2e-5)
        print("RNN 전체·최종·마지막",h.shape,state.shape,last.shape)
    elif kind=="lstm":
        r = net.body
        h,(hn,cn)=r(x)
        _,(h1,c1)=r(x[:,:1,:])
        h0=x.new_zeros((len(x),r.hidden_size))
        c0=torch.zeros_like(h0)
        gates = F.linear(x[:,0,:], r.weight_ih_l0, r.bias_ih_l0) + F.linear(h0, r.weight_hh_l0, r.bias_hh_l0)
        i, f, g, o = gates.chunk(4, dim=-1)
        cell = f.sigmoid()*c0 + i.sigmoid()*g.tanh()
        hidden = o.sigmoid()*cell.tanh()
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
        packed = F.linear(z,attn.in_proj_weight,attn.in_proj_bias)
        q,k,v = [u.reshape(B,T,heads,d).transpose(1,2) for u in packed.chunk(3,dim=-1)]
        scores = (q @ k.transpose(-2,-1)) / d**0.5
        alpha = scores.softmax(dim=-1)
        mix = (alpha @ v).transpose(1,2).reshape(B,T,H)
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
