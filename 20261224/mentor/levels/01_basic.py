"""기본필수 · 실제 관찰값을 기준으로 판정하기 · --test는 예시 데이터만 쓰며 서비스 실측이 아닙니다."""
import sys
def evaluate(gpu_n,cpu_n,local,cloud):
    # 두 환경에서 관찰한 유효 벡터 수와 실제 Agent 호출 결과를 따로 봅니다.
    # 해설 B1. 두 건수가 모두 180이어야 합니다.
    ok = gpu_n == 180 and cpu_n == 180
    # 해설 B2. 미실행을 통과로 바꾸지 마세요.
    if not ok or 'fail' in (local,cloud):return 'fail'
    return 'pass' if local==cloud=='pass' else 'not_run'

def test():
    assert evaluate(180,180,'pass','pass')=='pass'
    assert evaluate(180,180,'not_run','pass')=='not_run'
    assert evaluate(180,179,'pass','pass')=='fail'
    print("판정 로직 예시 통과 · 실제 서비스 검증은 별도입니다.")

if __name__=="__main__":
    if "--test" in sys.argv:
        test(); sys.exit(0)
    print("미확인 건수는 -1로 쓰지 말고 확인 후 다시 실행하세요.")
    g=int(input("Local eligible 수 > "))
    c=int(input("EC2 eligible 수 > "))
    print(evaluate(g,c,input("Local 실제 질의 pass/fail/not_run > ").strip(),
                         input("EC2 실제 질의 pass/fail/not_run > ").strip()))
