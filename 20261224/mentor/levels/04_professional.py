"""특심화 · 운영 전환 조건과 보류 사유 판정 · --test는 예시 데이터만 쓰며 서비스 실측이 아닙니다."""
import sys
def evaluate(row):
    # 해설 P1. 서버가 다르더라도 배포 코드의 지문은 같아야 합니다.
    issues=[]
    if not row['same_app']:issues.append('APP_MISMATCH')
    # 해설 P2. 재생성 뒤에도 데이터와 읽기 전용 권한을 확인합니다.
    if row['eligible']!=180:issues.append('DB_COUNT')
    if row['reader_write']:issues.append('DB_WRITE')
    # 해설 P3. 유료 허용 상태와 실검증 누락을 보류 사유로 남깁니다.
    if row['paid']:issues.append('PAID_ENABLED')
    if not row['both_verified']:issues.append('UNVERIFIED')
    return ('HOLD',issues) if issues else ('READY',[])

def test():
    x=dict(same_app=True,eligible=180,reader_write=False,paid=False,both_verified=True)
    assert evaluate(x)==('READY',[])
    assert evaluate(dict(x,reader_write=True,paid=True))==('HOLD',['DB_WRITE','PAID_ENABLED'])
    assert evaluate(dict(x,same_app=False,eligible=0,both_verified=False))==('HOLD',['APP_MISMATCH','DB_COUNT','UNVERIFIED'])
    print("판정 로직 예시 통과 · 실제 서비스 검증은 별도입니다.")

if __name__=="__main__":
    if "--test" in sys.argv:
        test(); sys.exit(0)
    def yn(text):
        v=input(text+" (y/n) > ").strip().lower()
        if v not in ('y','n'):raise SystemExit("y 또는 n으로 입력하세요.")
        return v=='y'
    print(evaluate(dict(same_app=yn("두 앱 지문 일치"),eligible=int(input("재생성 후 유효 벡터 수 > ")),
        reader_write=yn("reader_write가 true"),paid=yn("paid가 true"),
        both_verified=yn("Local과 EC2의 Peer·실제 질의와 출처까지 모두 통과"))))
