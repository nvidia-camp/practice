# Daily-s07-v1 받는 사람 안내

개발 폴더 안의 원본은 양식입니다. 개발자가 `python pack.py s07 v1`로 만든 `out/Daily-s07-v1.zip`을 받으세요.

1. Docker Desktop의 Linux 컨테이너, 최신 Compose 플러그인과 Git for Windows의 Git Bash를 준비합니다. 엔진 플랫폼과 아래 이미지 정보를 대조합니다. 디스크 여유 6GB 이상을 권장합니다. 소스, Python 설치, 유료 키는 필요 없습니다.
2. 신뢰하는 전달자가 별도로 알려 준 SHA-256과 `sha256sum Daily-s07-v1.zip` 출력을 비교합니다. 새 위치에 압축을 풀고 스크립트를 확인합니다.
3. `start.sh`가 보이는 폴더에서 Git Bash를 열고 아래 한 줄을 실행합니다.

```bash
bash start.sh
```

4. 준비 완료 후 [내 PC의 서비스](http://127.0.0.1:18090/)를 엽니다. A의 개발 서버를 중지하고 직접 검증합니다.

- `가을 겨울 가을`을 입력하고 분석합니다. 가을 2회, 겨울 1회와 요청 시각을 대조합니다. 이 예제는 계산 결과를 영구 저장하지 않습니다. 앱을 교체했다면 개발자가 적은 시험 과제를 따릅니다.

## 종료와 문제 해결

```bash
docker compose ps -a
docker compose logs --tail 20 web
bash stop.sh
```

`images.tar`는 이미지 묶음, `images.txt`는 태그·ID·플랫폼 목록, `manifest.sha256`은 파일 검사용입니다. `compose.yaml`이 연결을 정의합니다. `start.sh`가 등록·기동하고 `stop.sh`는 이 프로젝트만 내립니다.

버전이나 포트가 겹치면 기존 폴더와 소유자를 확인합니다. 파일 검증 실패 시 원본을 다시 받습니다. 플랫폼이 다르면 호환되는 빌드를 요청합니다. 다른 이미지나 볼륨을 지우지 마세요. 실제 개인정보 사용, 외부 공개와 실행 폴더 재배포를 금합니다.
