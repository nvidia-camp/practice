"""심화 · 무료 health 왕복 시간의 중앙값 비교 · --test는 예시 데이터만 쓰며 서비스 실측이 아닙니다."""
import sys
from statistics import median
from math import isfinite
def evaluate(local,cloud):
    # 해설 A1. 각 표본이 세 개 이상인지 확인합니다.
    if min(len(local),len(cloud))<3:return 'insufficient'
    # 해설 A2. 음수·0·무한대는 측정값으로 받지 않습니다.
    if any(v<=0 or not isfinite(v) for v in local+cloud):return 'invalid'
    # 해설 A3. 중앙값과 배율을 계산합니다. 이 값은 GPU 추론 속도가 아닙니다.
    a,b=median(local),median(cloud)
    return {'local_ms':a,'cloud_ms':b,'ratio':round(b/a,2)}

def test():
    assert evaluate([10,90,20],[20,30,90])=={'local_ms':20,'cloud_ms':30,'ratio':1.5}
    assert evaluate([1],[2])=='insufficient'
    assert evaluate([1,2,3],[1,0,3])=='invalid'
    print("판정 로직 예시 통과 · 실제 서비스 검증은 별도입니다.")

if __name__=="__main__":
    if "--test" in sys.argv:
        test(); sys.exit(0)
    def ask(where):
        return [float(x) for x in input(where+" /health elapsed_ms를 공백으로 구분 > ").split()]
    print(evaluate(ask("Local"),ask("EC2")))
