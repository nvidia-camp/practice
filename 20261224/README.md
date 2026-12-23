# Day 05 · 2026.12.24 · 멘티용 · Mentee

먼저 압축을 풀어 `C:\workspace\day05\mentee\project\lab.py`가 보이게 한 뒤 **[START.html](START.html)** 을 Chrome 또는 Edge에서 엽니다. 웹서버가 필요 없습니다. 실습용 패키지·모델 설치와 AWS는 인터넷이 필요합니다.

오전과 오후에 본인의 11/27 완성 코드를 각각 Docker로 배포합니다. 00부터 순서대로 진행합니다. 처음에는 11/27 프로젝트의 원본을 그대로 두고 배포 복사본을 만듭니다. 서버 자원 사용과 유료 질의는 수업 승인 범위에서만 진행합니다.

## Windows 기본 터미널 설정

Git for Windows를 설치한 뒤 VS Code에서 `project` 폴더를 엽니다. 프로젝트 설정에 따라 Windows의 새 터미널은 Git Bash를 사용합니다. 다른 셸이 열리면 VS Code에서 `Ctrl+Shift+P` → **Terminal: Select Default Profile** → **Git Bash**를 선택하고 **터미널 → 새 터미널**을 엽니다. 목록에 없으면 [Git for Windows](https://git-scm.com/download/win)를 설치한 뒤 VS Code를 다시 시작합니다. PC 명령은 Git Bash에서, SSH 접속 후의 명령은 EC2의 Ubuntu 셸에서, 컨테이너 명령은 Docker 컨테이너 안에서 실행합니다.

## 교시별 문서

- [00  준비와 개인 소스 가져오기](guide/00_시작하기.md)
- [01  Docker와 첫 컨테이너](guide/01_Docker_기초.md)
- [02  개발환경과 파일 작성](guide/02_로컬_개발환경.md)
- [03  GPU 빌드와 보고서 DB](guide/03_GPU_Agent와_DB.md)
- [04  로컬 서비스와 상호 접속](guide/04_로컬_통합실습.md)
- [05  AWS 비용·권한·S3](guide/05_AWS와_S3.md)
- [06  EC2 개발환경 구축](guide/06_EC2_개발환경.md)
- [07  CPU 배포와 DB 복원](guide/07_CPU_배포와_복원.md)
- [08  배포 자동화와 운영 검증](guide/08_최종_서비스_검증.md)
- [09  오류 해결과 재개](guide/09_오류해결.md)
- [10  자원 정리와 제출](guide/10_종료와_제출.md)

## 배포 자동화

08번 04절에서 [실행 스크립트](project/deploy.sh)와 [Bash 작성 연습](levels/05_deploy.sh)을 사용합니다. 03~04번의 GPU 초기 구축과 07번의 CPU 복원을 한 명령으로 실행할 수 있습니다. 시작 전 실습 환경과 개인 코드 준비는 00~02번을 따르세요.

## 파일 사용법

- `project`는 실습 도우미, Dockerfile, 장치별 Compose, 원본 SQL과 설정을 담은 시작 폴더입니다.
- `levels`는 4단계 운영 판정 연습입니다. 기본필수 이후의 과제는 선택입니다.
- `forms`의 명세서와 결과보고서에 실제로 확인한 결과만 적습니다. 지원되는 편집기에서 사본을 열어 사용하세요.
- 08번이 끝나면 10번의 AWS 종료 절차를 확인합니다. `.env`, 토큰, 개인키, DB 백업과 소스 ZIP은 제출하지 않습니다.
