"""응용 · Agent 장애와 DB 장애를 구별하기 · --test는 예시 데이터만 쓰며 서비스 실측이 아닙니다."""
import sys
def evaluate(before,down,db_alive,restored):
    # 해설 I1. 첫 연결 실패는 장애 주입 전부터 서비스가 준비되지 않은 경우입니다.
    if not before:return 'baseline_missing'
    # 해설 I2. Agent를 멈췄을 때 요청이 계속 성공한다면 대상을 재확인합니다.
    if down:return 'check_target'
    if not db_alive:return 'db_problem'
    # 해설 I3. DB가 살아 있는 상태에서 API 복구 여부를 판정합니다.
    return 'recovered' if restored else 'agent_not_ready'

def test():
    assert evaluate(True,False,True,True)=='recovered'
    assert evaluate(True,True,True,True)=='check_target'
    assert evaluate(True,False,False,True)=='db_problem'
    assert evaluate(False,False,True,True)=='baseline_missing'
    assert evaluate(True,False,True,False)=='agent_not_ready'
    print("판정 로직 예시 통과 · 실제 서비스 검증은 별도입니다.")

if __name__=="__main__":
    if "--test" in sys.argv:
        test(); sys.exit(0)
    def yn(text):
        t=input(text+" (y/n) > ").lower().strip()
        if t not in ('y','n'):raise SystemExit("y 또는 n으로 응답하세요.")
        return t=='y'
    print(evaluate(yn('중지 전 peer 성공'),yn('중지 중 peer 성공'),yn('DB healthy 유지'),yn('재시작 후 peer 성공')))
