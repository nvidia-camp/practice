# 백업을 복원하고 같은 Agent를 CPU로 배포하기

**7교시 · 73~80쪽**　오전의 소스와 모델 버전은 유지하고 서버 주소·키·장치 설정은 EC2용으로 새로 만듭니다.

**실행 경로 선택**　첫 학습은 아래 단계를 따릅니다. 자동 배포를 선택했다면 이 문서의 01절에서 전송본 검증과 `07_db_action` 입력까지 마치고 08번 04절의 CPU 명령을 실행합니다. 성공하면 `python3 lab.py share`로 공개 정보를 확인하고 이 문서 06절로 돌아옵니다.

## 01　작업 위치와 소스 확인

**탭 B · EC2**에서 시작합니다. 접속이 끊겼으면 6교시의 SSH 접속만 반복합니다.

**EC2 Ubuntu 셸**

```bash
cd ~/day05/project
python3 lab.py verify
cat compose.cpu.yaml
```

오전 GPU 설정과 다르게 `DEVICE: cpu`와 CPU용 PyTorch 주소가 있습니다. GPU 예약이 없어야 합니다. `model_contract.json`의 revision은 오전에 모델을 내려받을 때 확정했던 버전의 지문입니다.

> **직접 입력**　`tasks.json`에서 `07_db_action`의 TODO를 수정합니다. EC2에서 `nano tasks.json`을 실행합니다. 새 데이터를 만드는 seed와 기존 백업을 복원하는 restore 중 오후에 필요한 동사를 고릅니다. Ctrl+O → Enter → Ctrl+X로 저장합니다.

**EC2 Ubuntu 셸**

```bash
python3 lab.py init cpu s07
python3 lab.py build
```

**성공 기준**은 `device=cpu`, `tensor=[2.0, 4.0]`입니다. CPU 전용 PyTorch라면 `cuda_build`는 `null`로 표시됩니다. `s07-cpu`는 오전의 `s07-gpu`와 다른 서버입니다. 새로운 DB 암호와 토큰이 생기므로 오전 파일을 복사하지 않습니다.

## 02　CPU 이미지 안에서 본인의 코드 읽기

**EC2 Ubuntu 셸**

```bash
python3 lab.py db
python3 lab.py ps
```

**EC2 Ubuntu 셸**

```bash
python3 lab.py shell
```

`db`가 `healthy`로 바뀌고 `/app`에서 셸이 열려야 합니다. 다음 블록은 그 안에서 실행합니다.

**컨테이너 셸**

```bash
pwd
ls app
python -m pip check
python -c "from app.main import create_app; print([r.path for r in create_app().routes])"
python -c "import torch; print(torch.tensor([3],device='cpu')*2)"
exit
```

오전과 같은 API 주소와 CPU 계산 결과 `tensor([6])`을 확인합니다. `exit` 후 EC2의 프롬프트인지 확인합니다.

## 03　오전 DB를 새 볼륨에 복원

**EC2 Ubuntu 셸**

```bash
python3 lab.py restore
python3 lab.py reader
python3 lab.py verify-db
```

도우미는 전송 파일의 해시를 다시 구한 후 표가 없는 DB인지 확인합니다. `pg_restore`는 오전의 스키마·데이터·벡터를 함께 복원합니다. 조회 계정은 EC2에서 새로 구성합니다. **여기서는 seed와 index를 다시 실행하지 않습니다.**

`reports`, `vectors`, `ready`, `eligible`이 각각 180이고 `reader_write=false`인지 확인합니다. 하나라도 다르면 09번으로 갑니다. DB가 이미 복원된 상태라면 `restore`를 반복하지 않습니다.

## 04　동일한 버전으로 CPU 검색 확인

**EC2 Ubuntu 셸**

```bash
python3 lab.py models
python3 lab.py probe
```

오전에 생성한 두 모델의 revision을 읽고 EC2에 동일 버전을 내려받습니다. `rerank_verified=true`와 `device=cpu`, `reports=[1]`, `model_calls=0`이 기대 결과입니다. 메모리가 부족하면 09번의 점검 순서를 따릅니다.

## 05　실제 EC2 공인 IPv4로 인증서 발급과 기동

**탭 B**에서 아래 블록을 붙여넣고 읽기 프롬프트가 뜨면 AWS 콘솔의 **퍼블릭 IPv4 주소**를 입력합니다. 주소 입력을 받는 명령은 한 줄씩 실행하세요.

**EC2 Ubuntu 셸**

```bash
read -r -p "EC2 public IPv4 > " PUBLIC_IP
```

**EC2 Ubuntu 셸**

```bash
python3 lab.py tls "$PUBLIC_IP"
python3 lab.py serve
python3 lab.py ps
python3 lab.py share
```

개인 번호가 `s07`이면 `outputs/s07-cpu.crt`가 만들어집니다. EC2의 사설 IP는 인증서에 넣지 않습니다. 서비스는 하나의 Uvicorn 프로세스가 요청을 처리합니다.

## 06　Windows에서 내 EC2에 접속

**탭 A · 내 PC**에서 6교시에 만든 `$key`와 `$ec2` 변수를 확인합니다. 빈 값이면 6교시 02의 변수 설정을 다시 합니다. 아래 예시의 파일명은 본인 번호로 바꿉니다.

**Windows · Git Bash**

```bash
mkdir -p peers
scp -i "$key" "ubuntu@${ec2}:~/day05/project/outputs/s07-cpu.crt" ./peers/
python -c 'import socket, sys; socket.create_connection((sys.argv[1], 18080), timeout=5).close(); print("TCP OK")' "$ec2"
```

**탭 B**에서 토큰을 본인만 볼 수 있도록 확인합니다.

**EC2 Ubuntu 셸**

```bash
python3 lab.py token
```

**탭 A**에서 실행하고 EC2의 공인 IPv4, `s07-cpu`, 인증서 지문, 앱 지문, EC2용 실습 토큰을 순서대로 입력합니다.

**Windows · Git Bash**

```bash
python lab.py peer
```

`/healthz` 응답의 `app_id`는 오전과 같고 `service_id` 끝은 `-cpu`여야 합니다. `/health`의 `device=cpu` 및 `eligible_vectors=180`을 확인합니다. 8교시 짝 검증을 위해 서버는 켜 둡니다.

## 완료 확인

- [ ] EC2에서 개발 점검과 CPU 이미지 기동을 마쳤습니다.
- [ ] 사본의 해시와 DB 유효 벡터 180개, CPU 실제 검색을 확인했습니다.
- [ ] Windows에서 본인 EC2에 접속했고 유료 모드는 OFF입니다.


