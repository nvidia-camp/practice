# 1~8교시 · 현재 교시의 과제와 결과 검사  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 앞선 교시까지 저장한 뒤 해당 교시 한 줄만 실행하세요. 3~5교시 학습·평가 명령은 sequence.py 상단에 있습니다.
# python test_work.py 1  # 1교시 · 표본 확인
# python test_work.py 2  # 2교시 · RNN 확인
# python test_work.py 3  # 3교시 · run3 학습 후
# python test_work.py 4  # 4교시 · run4 학습 후
# python test_work.py 5  # 5교시 · run4 최종 시험 후
# python test_work.py 6  # 6교시 · 모델 복원 후
# python test_work.py 7  # 7교시 · Agent 검사
# python test_work.py 8  # 8교시 · 통합 검사
# 3~5교시 결과 폴더를 변경한 경우에만 --out으로 지정하세요. 예를 들어 4교시라면 다음과 같습니다.
# python test_work.py 4 --out run4_new
# 7교시 실제 서버 요청은 existing_app.py 상단을 따르세요. 8교시 검사는 check.py --full을 포함합니다.

"""채운 과제의 결과를 빠르게 검사합니다. 한 교시씩 순서대로 실행합니다."""
from pathlib import Path
from lab import ROOT, require
import argparse, json, math, torch, datetime as dt
from assets import checked

def check_training(hour, out):
    """임시 한 배치 연습과 실제 학습 결과를 구분합니다. 시험은 다시 실행하지 않습니다."""
    from sequence import KINDS
    if out.resolve() == (ROOT / "weights").resolve():
        raise SystemExit("weights는 시연용입니다. --out으로 직접 학습한 결과 폴더를 지정하세요.")
    path = out / "scores.json"
    if not path.is_file():
        models = "--models rnn lstm " if hour == 3 else ""
        raise SystemExit(f'{path}이 없습니다. 먼저 python sequence.py {models}--out "{out}" 명령으로 학습하세요.')
    report = json.loads(path.read_text(encoding="utf-8"))
    rows = report["models"]
    required = set(KINDS[:2] if hour == 3 else KINDS)
    if len(rows) != len(required) or {r["kind"] for r in rows} != required:
        raise SystemExit(f"{out}의 모델 구성이 다릅니다. {', '.join(sorted(required))} 학습 결과가 필요합니다.")
    assert report["sizes"] == [3259, 731, 365], "정답 날짜로 나눈 표본 수를 확인하세요."
    checked(ROOT / "power.csv", report["data_sha256"])
    for row in rows:
        kind = row["kind"]
        file = out / (kind + ".pt")
        checked(file, report["files"][file.name])
        ck = torch.load(file, map_location="cpu", weights_only=True)
        assert len(row["history"]) == report["epochs"] >= 1, "훈련 회차별 기록이 누락됐습니다."
        best = min(row["history"], key=lambda item: item["mae"])
        assert ck["kind"] == kind and ck["epoch"] == row["epoch"] == best["epoch"], "선택 회차가 다릅니다."
        assert math.isfinite(row["mae"]) and math.isclose(row["mae"], best["mae"], rel_tol=1e-5, abs_tol=1e-5)
        assert ck["validation"].shape == (731,)
        torch.testing.assert_close(ck["validation"], torch.tensor(row["predictions"]))
    assert min(rows, key=lambda item: item["mae"])["kind"] == report["winner"], "검증 MAE 최저 후보를 확인하세요."
    print("학습 기록·가중치 확인", out, "선정", report["winner"])
    if hour == 5:
        path = out / "test.json"
        if not path.is_file():
            raise SystemExit(f'{path}이 없습니다. 먼저 python sequence.py --out "{out}" --final 을 실행하세요.')
        result = json.loads(path.read_text(encoding="utf-8"))
        assert report["winner"] == result["winner"], "검증에서 확정한 모델과 시험 모델이 다릅니다."
        for key in ("test", "test_baseline"):
            row = result[key]
            assert math.isfinite(row["rmse"]) and 0 <= row["mae"] <= row["rmse"] + 1e-5
        gain = 100 * (1 - result["test"]["mae"] / result["test_baseline"]["mae"])
        assert math.isclose(result["gain_pct"], gain, rel_tol=1e-6, abs_tol=1e-5)
        print(result)


def check_agent(core, data, expected):
    # 서버가 없어도 실제 라우터와 학생이 구현한 HTTP 인자, 도구, MCP를 각각 검사합니다.
    from unittest.mock import patch
    from fastapi.testclient import TestClient
    from existing_app import app
    from model_slot import forecast
    from agent_demo import demo, ToolAdapter
    from agent_tools import run, HttpModel
    from mcp_client import session
    assert forecast(core, data[2]) == expected[2]
    assert run(core) == expected, "세 LangChain 도구의 응답을 확인하세요."
    assert demo(ToolAdapter(core), data) == expected
    with TestClient(app) as client:
        assert client.get("/ai-core/health").status_code == 200
        for req, answer in zip(data, expected):
            body = req.model_dump(mode="json")
            response = client.post("/ai-core/predict", json=body)
            assert response.status_code == 200 and response.json() == answer
            # 외부 포트를 열지 않고 HttpModel의 요청 주소와 직렬화 옵션을 점검합니다.
            remote = HttpModel("http://testserver")
            with patch("httpx.post", return_value=response) as send:
                assert remote.invoke(req) == answer
                send.assert_called_once()
                # URL을 위치 인자나 이름 인자로 넘기는 두 구현을 모두 허용합니다.
                args, options = send.call_args
                assert (args[0] if args else options.get("url")) == remote.url
                assert options.get("json") == body and options.get("timeout") == 15
                assert options.get("trust_env") is False
    with session() as client:
        for name, field in (("classify_table", "values"), ("classify_photo", "image_b64"), ("forecast_power", "days")):
            schema = client.tools[name]["inputSchema"]
            assert set(schema["properties"]) == set(schema["required"]) == {field}, "MCP 입력 스키마를 확인하세요."
        assert demo(client, data) == expected
    print("앱 내부 검사 통과 · 실제 서버와의 통신은 requests_demo.py로 별도 확인하세요.")


def main(n, out=None):
    if not __debug__:raise SystemExit("파이썬의 -O 옵션을 제거하세요.")
    require(n)
    torch.set_num_threads(2)
    if n<=4:
        from sequence import read_series, features, windows, Forecast, fit
        from inspect_step import inspect
        dates,raw=read_series()
        cut=dates.index(dt.date(2015,1,1))
        m,s=raw[:cut].mean(),raw[:cut].std(unbiased=False)
        F=features(dates,raw,m,s)
        X,y=windows(F,raw)
        assert X.shape==(4355,28,3) and y.shape==(4355,)
        assert y.dtype==torch.float32 and torch.equal(y,raw[28:])
        assert torch.allclose(F[:,0]*s+m,raw)
        assert torch.allclose(F[:,1:].square().sum(dim=1),torch.ones(len(raw)),atol=1e-5)
        torch.testing.assert_close(F[1,1:],torch.tensor([0.,1.]),atol=1e-5,rtol=0.)
        assert F[2,1]>0 and F[0,1]<0, "화요일과 일요일의 사인 부호를 대조하세요."
        for i in [0,3259,3990,4354]:
            assert torch.equal(X[i],F[i:i+28]) and y[i].item()==raw[i+28].item()
        if n==1:
            from inspect_step import audit_input
            audit_input(dates,raw,X,y)
        else:
            name={2:"rnn",3:"lstm",4:"transformer"}[n]
            inspect(name)
            model=Forecast(name)
            pred=model(X[:4])
            assert pred.shape==(4,)
            pred.sum().backward()
            assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters())
        if n in [3,4]:
            import tempfile
            with tempfile.TemporaryDirectory() as tmp:
                row=fit(name,X[:64],y[:64],48,64,m.item(),s.item(),"cpu",1,Path(tmp))
                assert row["epoch"]==1 and (Path(tmp)/(name+".pt")).exists()
            print("CPU 한 배치 연습 완료 · 저장된 실제 학습 결과를 확인합니다.")
    if n in (3, 4, 5):
        from sequence import result_dir
        check_training(n, result_dir(out, n))
    if n>=6:
        from ai_core import Core,samples,Table,image_model
        data=samples()
        core=Core()
        first,photo,power=[core.invoke(x) for x in data]
        rev=Table(task="table",values=dict(reversed(list(data[0].values.items()))))
        assert core.invoke(rev)==first
        for task, value in (("table", first), ("image", photo)):
            assert value["task"] == task and value["model"] and value["label"]
            assert 0 <= value["score"] <= 1
        assert photo["label"] == core.image_reference["label"]
        assert abs(photo["score"] - core.image_reference["score"]) <= 1e-4
        assert power["date"]=="2015-01-01" and power["unit"]=="GWh"
        if n==6:
            # 기존 DNN 복원도 검사합니다. 개인 잔차망만 학습한 경우에도 I-06-01을 검증합니다.
            from ai_core import table_model
            older = table_model(core.t)
            assert not older.training
            with torch.inference_mode():
                assert older(torch.zeros(1, len(core.t["columns"]))).shape == (1, len(core.t["classes"]))
            for model, task in ((core.tab, "table"), (core.cnn, "image")):
                spec = core.info()[task]
                if spec["model"] == "project":
                    assert spec["blocks"] == 2 and not model.training
                    assert spec["params"] == sum(p.numel() for p in model.parameters())
                    print(task, spec["architecture"], spec["width"], spec["params"], spec["device"])
            # 외부 파일을 내려받지 않고 임시 가중치로 출력층 호환성만 검사합니다.
            from torchvision.models import resnet18
            cfg=dict(core.i["config"],classes=["A","B","C"])
            reference=resnet18(weights=None,num_classes=3)
            tmp=image_model(dict(config=cfg,mode="head",state=reference.state_dict()))
            assert tmp.fc.out_features==3 and not tmp.training
            print("임시 전이학습 구조 점검 완료 · 실제 정확도 평가 제외")
        print(first,photo,power)
    if n == 7:
        check_agent(core, data, [first, photo, power])
    if n==8:
        from check import main as check_all
        check_all(True)
    print(n,"교시 점검 통과")

if __name__=="__main__":
    parser = argparse.ArgumentParser(description="교시별 과제와 실행 결과 확인")
    parser.add_argument("hour", type=int, choices=range(1, 9))
    parser.add_argument("--out", type=Path, help="3~5교시에 확인할 학습 결과 폴더")
    args = parser.parse_args()
    if args.out is not None and args.hour not in (3, 4, 5):
        parser.error("--out은 3~5교시 점검에 사용하세요.")
    main(args.hour, args.out)
