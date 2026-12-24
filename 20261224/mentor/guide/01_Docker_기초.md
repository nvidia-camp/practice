# 이미지에서 첫 컨테이너 실행하기

**1교시 · 16쪽**　내 컴퓨터의 Docker가 Linux 프로그램을 실행할 수 있는지 확인합니다.

## 01　Docker Desktop 준비

**Windows 화면**에서 시작 메뉴 → Docker Desktop을 엽니다. 엔진이 실행 중으로 표시될 때까지 기다립니다. WSL은 Windows 안에서 Linux 프로그램을 실행하는 기능이고, WSL 2는 가벼운 가상 머신에서 실제 Linux 커널을 실행합니다. Docker Desktop은 이 커널을 이용해 Linux 컨테이너를 띄울 수 있습니다.

**Windows · Git Bash**

```bash
wsl.exe --status
wsl.exe -l -v
docker version
docker compose version
docker info --format '{{.OSType}}'
```

`docker version`의 Client는 명령을 보낸 프로그램이고 Server는 요청을 처리한 엔진입니다. **둘 다 표시**되고 마지막 출력이 `linux`인지 봅니다. 배포판 이름은 PC마다 다릅니다. 개인 Ubuntu 배포판 이름 자체는 성공 기준이 아닙니다.

## 02　이미지를 내려받고 일회용 컨테이너 실행

이미지는 Python과 실행에 필요한 파일을 담은 틀입니다. 컨테이너는 그 틀에서 만든 실행 공간입니다. 태그 `3.13-slim`은 사용할 Python 계열과 가벼운 이미지 구성을 지정합니다.

**Windows · Git Bash**

```bash
docker pull python:3.13-slim
docker image ls python
docker run --rm python:3.13-slim python -c "import sys,platform; print(sys.version.split()[0],platform.system())"
```

**예상 결과**는 `3.13.x Linux`입니다. `--rm`은 명령이 끝나면 이번 컨테이너를 정리합니다. 이미지는 남습니다.

## 03　컨테이너의 시작과 종료 직접 비교

아래 명령을 한 줄씩 실행합니다. `-d`는 뒤에서 계속 실행하고 `-it`는 나중에 입력할 수 있는 터미널을 붙입니다. `exec`는 이미 실행 중인 컨테이너에 명령을 보냅니다.

**Windows · Git Bash**

```bash
docker run -dit --name d05-first python:3.13-slim bash
docker exec d05-first python --version
docker stop d05-first
docker ps -a --filter "name=d05-first"
docker start d05-first
docker ps --filter "name=d05-first"
```

`Exited`와 `Up`을 모두 관찰합니다. 다음 두 줄은 이번에 직접 만든 `d05-first`만 대상으로 하며, 다른 사람이 만든 같은 이름의 컨테이너라면 실행하지 않습니다.

**Windows · Git Bash**

```bash
docker stop d05-first
docker rm d05-first
docker image ls python
```

## 04　오전 장치 확인

**Windows · Git Bash**

```bash
nvidia-smi
docker run --rm --gpus all python:3.13-slim nvidia-smi
```

`--gpus all`은 컨테이너에 GPU 사용을 요청합니다. 두 위치에 GPU 이름이 보이는지 확인합니다. NVIDIA 유틸리티가 보이는 것과 실제 Tensor 연산 성공은 별개입니다. 3교시에 연산으로 확인합니다.

## 완료 확인

- [ ] Docker의 Server와 Linux 모드를 확인했습니다.
- [ ] 컨테이너를 지운 뒤에도 Python 이미지가 남았습니다.
- [ ] GPU 확인 결과를 기록했습니다. 오류는 09번으로 이동합니다.

> **멘토 메모**　질문해 보세요. “방금 컨테이너를 지웠는데 왜 다음 실행은 다운로드 없이 빠를까요?” 이미지 레이어가 로컬에 남는다는 답을 유도합니다. 네트워크가 느린 교실은 Python 이미지와 3교시의 대용량 빌드를 사전에 준비합니다.
