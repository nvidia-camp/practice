# Docker Desktop 설치하기 (처음 하는 사람용)

12/24 실습 전에 **딱 한 번** 하는 준비입니다. 순서대로 따라 하면 됩니다.

> **왜 하나요?** Docker는 프로그램을 "컨테이너"라는 상자에 담아 실행합니다. 이 상자는 Linux에서 돌아가서, Windows에 작은 Linux(WSL 2)를 먼저 깔고 그 위에 Docker Desktop을 올립니다.

---

## 1단계. WSL 2 설치 (5분 + 재부팅)

1. 시작 버튼을 **우클릭**하고 **터미널(관리자)** 또는 **Windows PowerShell(관리자)** 를 누릅니다.
   - "앱이 디바이스를 변경하도록 허용하시겠어요?"가 뜨면 **예**를 누릅니다.
   - 창 제목이나 경로에 `C:\WINDOWS\system32`가 보이면 관리자 창이 맞습니다.
2. 아래를 입력하고 Enter를 누릅니다.
   ```powershell
   wsl --install
   ```
3. 설치가 끝나면 **PC를 재부팅**합니다.

### ⚠️ "WSL 설치가 손상된 것 같습니다"가 나오면

```
wsl: WSL 설치가 손상된 것 같습니다(오류 코드: Wsl/CallMsi/Install/REGDB_E_CLASSNOTREG).
아무 키나 눌러 WSL을 복구하거나 CTRL-C 취소하세요.
```

- 당황하지 말고 **아무 키나 누릅니다.** 이 오류는 예전 버전이 남아 있을 때 나옵니다.
- `Linux용 Windows 하위 시스템 버전을 3.0.5(으)로 업데이트하는 중입니다.`가 나오고 끝나면 성공입니다.
- **관리자 창이 아니면** 복구가 실패합니다. 실패하면 1번부터 관리자 창으로 다시 합니다.

### ✅ 성공 확인 (재부팅 후)

일반 PowerShell에서:

```powershell
wsl --status
```

`기본 버전: 2`가 보이면 됩니다.
"설치된 배포가 없습니다"라는 안내도 함께 나올 수 있는데 **정상**입니다. Ubuntu는 따로 설치하지 않아도 되고, Docker가 필요한 것을 알아서 만듭니다.

---

## 2단계. Docker Desktop 설치 (10분)

1. https://docs.docker.com/desktop/setup/install/windows-install/ 에 들어갑니다.
2. **Docker Desktop for Windows – x86_64** 를 눌러 설치 파일을 받습니다. (약 600MB)
3. 받은 `Docker Desktop Installer.exe`를 더블클릭합니다.
4. 설치 화면에 체크박스가 나오면:
   - ✅ **Use WSL 2 instead of Hyper-V** → 체크
   - ⬜ **Allow Windows Containers…** → 체크하지 **않음**
   - 체크박스 없이 바로 설치되는 경우도 있습니다. 그대로 진행하면 됩니다.
5. **Close** 또는 **Close and restart**가 나오면 누릅니다.

> 참고: 설치 위치가 `C:\Program Files`가 아니라 `C:\Users\<내이름>\AppData\Local\Programs\DockerDesktop`일 수 있습니다. 정상입니다.

---

## 3단계. Docker Desktop 처음 실행 (3분)

설치만 하고 실행하지 않으면 Docker가 동작하지 않습니다. **꼭 한 번 실행**합니다.

1. 시작 메뉴에서 **Docker Desktop**을 엽니다.
2. 약관 화면에서 **Accept**를 누릅니다.
3. 로그인이나 설문 화면은 **Skip**(건너뛰기)해도 됩니다.
4. 창 왼쪽 아래에 **Engine running**(초록색)이 뜰 때까지 기다립니다. 처음에는 1~2분 걸립니다.
5. 오른쪽 위 **톱니바퀴(Settings) → General**에서 **Use the WSL 2 based engine**이 체크돼 있는지 봅니다.

---

## 4단계. 잘 됐는지 확인 (2분)

**Git Bash를 새로 엽니다.** 설치 전에 열어 둔 창에서는 `docker`를 못 찾습니다.

```bash
docker version
```
→ `Client:`와 `Server:` **두 덩어리가 모두** 보이면 성공입니다.

```bash
docker info --format '{{.OSType}}'
```
→ `linux`가 나오면 성공입니다.

```bash
docker run --rm hello-world
```
→ `Hello from Docker!`가 나오면 **설치 완료**입니다. 🎉

### (NVIDIA 그래픽카드가 있는 노트북만) GPU 확인

```bash
docker run --rm --gpus all python:3.13-slim nvidia-smi
```
→ 그래픽카드 이름(예: `RTX 5080`)이 표에 보이면 성공입니다.

---

## 막히면 여기

| 이런 메시지가 나오면 | 이렇게 하세요 |
|---|---|
| `docker: command not found` | Git Bash를 **닫고 새로** 엽니다. VS Code 안의 터미널이면 **VS Code 전체를 껐다 켭니다.** (설치 전에 켜 둔 프로그램은 새 경로를 모릅니다.) 지금 창에서 바로 쓰려면 아래 한 줄을 실행합니다. |
| ↳ 바로 쓰는 한 줄 | `export PATH="$PATH:$(cygpath "$LOCALAPPDATA")/Programs/DockerDesktop/resources/bin"` |
| `docker version`에 `Server:`가 없음 / `dockerDesktopLinuxEngine` 오류 | Docker Desktop이 켜져 있는지, **Engine running**인지 봅니다. |
| `wsl --install`에서 손상 오류 | 1단계의 ⚠️ 부분을 봅니다. (관리자 창 + 아무 키) |
| GPU 확인에서 오류 | Windows에서 `nvidia-smi`가 되는지 먼저 봅니다. 안 되면 강사님께 알립니다. |

<details>
<summary>관리자 창에서 복구해도 계속 손상 오류가 날 때 (고급)</summary>

관리자 PowerShell에서 한 줄씩 실행한 뒤 재부팅합니다.

```powershell
Get-AppxPackage MicrosoftCorporationII.WindowsSubsystemForLinux | Remove-AppxPackage
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
winget install --id Microsoft.WSL --source winget
```
</details>

---

다음: 실습 안내서 `START.html`의 **1교시(Docker와 첫 컨테이너)** 로 갑니다.
