# 8교시 · 정상·오류 응답, 모델 교체와 원복 점검  |  강사 · Advanced
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentor/03_Advanced"
# 8교시 시연 전 check.py에서 해당 교시 해설과 구현을 확인하세요.
# 로컬 통합 검사 · 별도 서버를 띄울 필요가 없습니다.
# python check.py --full
# 교시 전체 점검을 하려면 다음 한 줄로도 같은 통합 검사가 실행됩니다. 두 번 실행할 필요는 없습니다.
# python test_work.py 8
# outputs/verification.json에서 오류 입력과 원복 결과를 확인하세요.

"""로컬 추론과 FastAPI, 선택적으로 실제 LangChain 및 MCP 결과를 대조합니다."""
from lab import Need

import argparse, datetime as dt, math
import torch
from fastapi.testclient import TestClient
from ai_core import Core,samples
from service import runtime
from existing_app import app
from lab import require,remaining,save_result
from mcp_client import session
from agent_tools import run

def check_paths(client,data,expected):
    def post(body):
        return client.post("/ai-core/predict",json=body)
    for req,exp in zip(data,expected):
        resp=post(req.model_dump(mode="json"))
        assert resp.status_code == 200 and resp.json() == exp
        print("200",resp.json())
    days=data[-1].model_dump(mode="json")["days"]
    # 해설 20261230-A-08-01 · 날짜와 소비량 오류 네 종류 만들기 [필수]
    # days는 오름차순 28일입니다. 마지막 날 누락, 역순, 첫 날짜 중복, 마지막 소비량 음수인 네 목록을 invalid에 담으세요.
    # 누락만 27일로 두고 나머지는 28일을 유지합니다. 원본 사전은 바꾸지 마세요.
    # 중복은 첫날을 두 번 넣고 마지막 날을 빼서 길이를 보존합니다. 음수는 마지막 사전을 복사해 값 하나만 바꿉니다.
    # 한 조건씩 바꾸면 422가 발생한 원인을 좁힐 수 있습니다.
    # BEGIN 20261230-A-08-01
    invalid = [days[:-1], days[::-1], days[:1]+days[:-1], days[:-1]+[dict(days[-1],gwh=-1)]]
    # END 20261230-A-08-01
    assert len(invalid) == 4
    assert days == data[-1].model_dump(mode="json")["days"], "잘못된 입력을 만들 때 원본을 보존하세요."
    assert sorted(len(case) for case in invalid) == [27, 28, 28, 28], "누락 사례만 27일입니다."
    assert any(case == list(reversed(days)) for case in invalid), "역순 사례를 확인하세요."
    assert any(len(case) == 28 and case[0]["date"] == case[1]["date"] for case in invalid), "첫날 중복 사례를 확인하세요."
    assert any(len(case) == 28 and case[-1]["gwh"] < 0 for case in invalid), "음수 사례를 확인하세요."
    for broken in invalid:
        assert post(dict(task="power",days=broken)).status_code==422
    assert post(dict(task="table",values={})).status_code==422
    assert post(dict(task="image",image_b64="!!!!")).status_code==422
    print("422 × 6")
    return post

def verify_swap(client,data,post,expected):
    body=data[-1].model_dump(mode="json")
    original=runtime.core
    old=client.get("/reports/63").json()
    assert old=={"id":63,"title":"전력 수요 보고서"}
    day=(data[-1].days[-1].date+dt.timedelta(days=1)).isoformat()
    swaps={}
    try:
        runtime.core = None
        assert post(body).status_code == 503
        assert client.get("/ai-core/health").status_code==503
        assert client.get("/reports/63").json()==old
        print("503 · 기존 조회 정상")
        for kind in ("rnn","lstm","transformer"):
            # 해설 20261230-A-08-02 · 업무 코드 유지한 채 모델 교체하기 [필수]
            # 반복문의 kind에 해당하는 Core를 만들어 테스트 앱의 runtime.core에 연결하세요.
            # 요청 body와 endpoint는 그대로 둡니다. 개인 POWER_DIR를 쓰면 세 종류의 체크포인트가 모두 필요합니다.
            # 생성자 인자가 환경 변수보다 우선합니다. 수업용 단일 테스트 프로세스에서만 이 방식으로 교체합니다. 실행 서버에서는 설정 변경 후 재시작합니다.
            # BEGIN 20261230-A-08-02
            runtime.core = Core(kind=kind)
            # END 20261230-A-08-02
            response = post(body)
            assert response.status_code == 200
            reply = response.json()
            # 해설 20261230-A-08-03 · 교체 전후 응답 규칙 검증하기 [필수]
            # reply는 교체 후 예측 사전입니다. model은 이번 kind, date는 미리 계산한 day, 단위는 GWh인지 동시에 검사하세요.
            # 모델이 달라졌으므로 예측값 자체가 이전과 같아야 한다는 조건은 넣지 마세요.
            # 다른 모델의 예측값은 달라도 됩니다. 다음 날짜와 단위는 고정하고 실제 요청한 모델로 바뀌었는지는 이름으로 확인합니다.
            # BEGIN 20261230-A-08-03
            assert reply["model"] == kind and reply["date"] == day and reply["unit"] == "GWh"
            # END 20261230-A-08-03
            assert reply["task"] == "power" and type(reply["value"]) in (float, int) and math.isfinite(reply["value"])
            assert reply == runtime.core.invoke(data[-1]), "교체된 모델의 직접 응답과 HTTP 본문이 다릅니다."
            assert client.get("/reports/63").json()==old
            # 전력 모델을 바꿨을 때 표와 사진의 동작까지 바뀌지 않는지 검사합니다.
            for other, ref in zip(data[:2], expected[:2]):
                assert post(other.model_dump(mode="json")).json() == ref
            swaps[kind]=reply
            print("교체",reply)
    finally:
        # 해설 20261230-A-08-04 · 검사가 실패해도 원래 모델 복구하기 [필수]
        # original은 교체 전에 보관한 모델 객체입니다. 예외가 나더라도 테스트 앱이 기존 모델을 사용하도록 참조를 복구하세요.
        # 원복 뒤 동일 입력의 응답과 기존 보고서 63번 조회가 처음과 일치해야 합니다.
        # finally는 정상 처리와 예외 양쪽에서 실행됩니다. 처음 객체를 재사용하면 새 파일 경로나 환경 변수에 영향을 받지 않습니다.
        # BEGIN 20261230-A-08-04
        runtime.core = original
        # END 20261230-A-08-04
    # 해설 20261230-A-08-05 · 원복 후 기준 응답 재확인하기 [필수]
    # 복구 직후 같은 body로 다시 요청하고 본문 전체를 최초의 전력 응답과 대조하세요. expected는 표·사진·전력 순입니다.
    # 기존 조회의 정상 여부는 아래에서 별도로 검사합니다.
    # 설정 복원만으로는 응답이 복구됐는지 알 수 없습니다. 동일한 날짜·가중치·전처리로 실제 예측 결과가 다시 일치해야 합니다.
    # BEGIN 20261230-A-08-05
    assert post(body).json()==expected[-1]
    # END 20261230-A-08-05
    assert client.get("/reports/63").json()==old
    assert runtime.core is original, "처음 보관한 모델 객체로 원복하세요."
    assert client.get("/ai-core/health").status_code == 200
    assert client.get("/reports/63").status_code == 200
    print("원복과 기존 API 확인 완료")
    return swaps

def main(full):
    if not __debug__:raise SystemExit("assert 검사를 위해 python -O 옵션을 빼세요.")
    # 전체 검사는 시작 전에 8교시까지의 빈칸을 확인합니다.
    require(8 if full else 7)
    torch.set_num_threads(2)
    data=samples()
    core=Core()
    expected=[core.invoke(q) for q in data]
    assert expected[1]["label"] == core.image_reference["label"]
    assert abs(expected[1]["score"] - core.image_reference["score"]) <= 1e-4
    assert len(core.t["columns"]) == 16 and len(core.t["classes"]) == 7
    results={"direct":expected}
    if full:
        tool=run(core)
        assert tool==expected
        results["langchain"]=tool
        with session() as client:
            via_mcp=[client.invoke(req) for req in data]
            assert via_mcp==expected
            bad=client.send("tools/call",dict(name="forecast_power",arguments={"days":[]}))
            assert bad["isError"] is True
            results["mcp"]=via_mcp
            print("MCP stdio OK · 빈 날짜 목록 거절")
    with TestClient(app) as client:
        assert client.get("/ai-core/health").status_code==200
        assert client.get("/ai-core/model-info").json()==core.info()
        responses = [client.post("/ai-core/predict", json=req.model_dump(mode="json")) for req in data]
        assert all(r.status_code == 200 for r in responses)
        observed = [r.json() for r in responses]
        assert observed==expected
        results["fastapi_in_process"]=observed
        if not full and any(t["hour"]==8 for t in remaining()):
            print("7교시 호출 확인 완료. 8교시 과제를 채우면 장애·교체·원복까지 검사합니다.")
            save_result("paths",results)
            return
        post=check_paths(client,data,expected)
        swaps=verify_swap(client,data,post,expected)
    save_result("verification",dict(paths=results,swaps=swaps,invalid=6,unavailable=503,restored=True))
    print("PASS ·",list(results))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--full", action="store_true", help="8교시 전체 과제와 장애·교체·원복까지 확인")
    main(p.parse_args().full)
