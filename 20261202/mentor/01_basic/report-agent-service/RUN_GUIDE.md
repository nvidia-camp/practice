# Day33 멘토 기본 실습 안내

clone한 `practice_assignment` 폴더에서 **Git Bash 터미널 두 개**를 엽니다. 양쪽에서 아래 명령을 실행하세요. `envs/.venv`의 위치가 다르면 이전 실습에 쓴 CUDA 가상환경 경로로 바꾸세요.

```
source envs/.venv/Scripts/activate
cd 20261202/mentor/01_basic/report-agent-service
python -c "import sys; print(sys.executable)"
```

마지막 줄에 사용하려는 가상환경의 `Scripts/python.exe`가 표시돼야 합니다.

## 터미널 A · 서버 실행

Day32 서버가 떠 있으면 `Ctrl+C`로 종료하세요.

**1. `.env` 준비** · 현재 폴더에 `.env`가 없을 때만 복사하세요.

```
cp .env.example .env
```

`.env`에 이전 실습의 `DATABASE_URL`과 `OPENAI_API_KEY`를 옮기고 `LLM_MODEL=gpt-6-luna`를 확인하세요.

**2. 환경 검사** · 서버를 켜기 전에 실행하세요.

```
python -m tools.check_environment
```

`준비 확인: cuda:0 report_agent_lab`이 나오면 통과입니다. 패키지 누락이나 SDK import 오류가 있을 때만 아래를 순서대로 실행하세요. 첫 줄이 기존 CUDA PyTorch 버전을 기록한 `outputs/torch_constraints.txt`를 만들고, 두 번째 줄이 그 파일을 읽습니다.

```
python -m tools.preserve_torch
python -m pip install -r requirements.txt -c outputs/torch_constraints.txt
python -m pip check
python -m tools.check_environment
```

**3. 보고서 확인과 서버 실행** · 63번의 `eligible`과 `embedding_fresh`가 `True`인지 확인한 뒤 서버를 켜세요.

```
python -m tools.check_report_db --report-id 63
python -m app.main
```

[Swagger](http://127.0.0.1:8000/docs) 제목이 **Day33 Report AI Management Service**이면 정상입니다. 터미널 A는 켜 둡니다.

## 터미널 B · 실습 실행

가상환경이 켜져 있고 현재 경로가 `20261202`인지 확인한 뒤, 아래를 **한 줄씩** 실행하세요. `--allow-db-write`는 실습용 DB 쓰기, `--allow-paid-llm`은 유료 모델 호출을 허용합니다.

```
python -m tools.run_lab 01 --live --allow-db-write
python -m tools.run_lab 02 --live --allow-db-write
python -m tools.run_lab 03
python -m tools.run_lab 04
python -m tools.run_lab 05 --live
python -m tools.run_lab 06 --live --allow-paid-llm
python -m tools.run_lab 07 --live --allow-db-write --allow-paid-llm
python -m tools.run_lab 08 --live --allow-paid-llm
```

01에서 서버 연결만 확인하려면 아래 명령을 사용하세요.

```
python -m tools.run_lab 01 --live
```

- **03·04**는 `자동 검사 통과`, 나머지는 마지막 줄의 `passed`를 확인하세요.
- **05 화면 확인**은 직접 만든 보고서로 등록 → 인덱싱 → 수정 → 재인덱싱 → 삭제를 실행하세요. [보고서 관리 화면](http://127.0.0.1:8000/)
- **08 최종 확인**은 전체 테스트 `231 passed`와 Live 결과 파일 `outputs/lab_08_live.json`의 `status: "passed"`입니다.
