"""5교시 · Advanced | 통합 Agent 실행 (교안 48~59쪽 · 2단계)

03_Advanced 폴더에서 python graph09/main.py를 실행하면 모의 환경으로 시작합니다.
실행 순서는 main.py → graph.py → nodes.py와 router.py입니다.
전력 서버가 준비되면 python graph09/main.py --live-power로 같은 경로를 확인하세요.
"""
from graph import build_graph

if __name__ == "__main__":
    from adapters.demo import run_demo

    # 호출 함수를 선택하는 단계와 실제 Graph 조립 단계를 분리합니다.
    run_demo(build_graph)
