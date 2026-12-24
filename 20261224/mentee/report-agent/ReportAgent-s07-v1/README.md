# ReportAgent-s07-v1 받는 사람 안내

개발 폴더 안의 원본은 양식입니다. 개발자가 `python pack.py s07 v1`로 만든 `out/ReportAgent-s07-v1.zip`을 받으세요.

1. Docker Desktop의 Linux 컨테이너, 최신 Compose 플러그인과 Git for Windows의 Git Bash를 준비합니다. 엔진 플랫폼과 아래 이미지 정보를 대조합니다. 디스크 여유 6GB 이상을 권장합니다. 소스, Python 설치, 유료 키는 필요 없습니다.
2. 신뢰하는 전달자가 별도로 알려 준 SHA-256과 `sha256sum ReportAgent-s07-v1.zip` 출력을 비교합니다. 새 위치에 압축을 풀고 스크립트를 확인합니다.
3. `start.sh`가 보이는 폴더에서 Git Bash를 열고 아래 한 줄을 실행합니다.

```bash
bash start.sh
```

4. 준비 완료 후 [내 PC의 서비스](http://127.0.0.1:18081/)를 엽니다. A의 개발 서버를 중지하고 직접 검증합니다.

- SAMPLE-01을 엽니다. HANDOFF-07-03을 쓰고 201 응답, ID, 상세와 요약을 비교합니다. 제목과 별칭은 자신의 번호에 맞게 바꿉니다.
- `database/`의 SQL을 빈 DB에만 실행합니다. `models/`는 읽기 전용 E5, `.env.example`은 견본입니다. 자동 생성한 실제 암호가 있는 `.env`는 이 PC의 원래 폴더에 보존하세요. A의 보고서가 없어야 정상입니다.
- `bash stop.sh && bash start.sh` 후 같은 ID가 남고 예시가 중복되지 않는지 확인합니다. 최초 DB 설정 실패 시 로그부터 확인합니다. 기존 볼륨을 삭제하거나 암호를 새로 생성하지 마세요.

## 종료와 문제 해결

```bash
docker compose ps -a
docker compose logs --tail 20 web
bash stop.sh
```

`images.tar`는 이미지 묶음, `images.txt`는 태그·ID·플랫폼 목록, `manifest.sha256`은 파일 검사용입니다. `compose.yaml`이 연결을 정의합니다. `start.sh`가 등록·기동하고 `stop.sh`는 이 프로젝트만 내립니다.

버전이나 포트가 겹치면 기존 폴더와 소유자를 확인합니다. 파일 검증 실패 시 원본을 다시 받습니다. 플랫폼이 다르면 호환되는 빌드를 요청합니다. 다른 이미지나 볼륨을 지우지 마세요. 실제 개인정보 사용, 외부 공개와 실행 폴더 재배포를 금합니다.
