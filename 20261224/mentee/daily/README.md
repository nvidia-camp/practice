# 일일 프로젝트 선택 예시

FastAPI와 Vanilla JS로 단어 빈도를 집계합니다. 다른 프로젝트를 선택해도 됩니다. 실습 안내서 7교시에서 시작합니다.

1. Dockerfile.practice를 Dockerfile로 복사하고 76쪽에 맞춰 app/, frontend/의 COPY 두 줄과 CMD를 작성합니다. requirements.txt는 실행 패키지 목록, .dockerignore는 빌드 입력 제한입니다.
2. 77쪽의 빌드와 실행 명령을 사용합니다. A의 교육망 포트는 8090, 내부는 8000입니다. 다른 PC의 짝이 입력한 결과와 로그를 대조합니다.
3. daily-web 컨테이너가 떠 있는 동안 이 폴더에서 `python pack.py s07 v1`을 실행합니다. s07은 배정 번호입니다. `Daily-s07-v1/`은 고정된 원본 양식입니다. 양식 폴더 이름은 바꾸지 않습니다.
4. `out/Daily-s07-v1.zip`만 전달하고 SHA-256을 따로 알려 줍니다. A를 끈 뒤 B가 새 경로에 풀고 bash start.sh로 기동합니다. 주소는 http://127.0.0.1:18090/ 입니다. 종료는 bash stop.sh입니다.

**개인화 아이디어**로 최소 글자 수 입력, 자주 쓰는 단어 제외, 상위 5개 표시 중 하나를 선택하고 시험 과제와 기대값을 README.md에 반영해 보세요.
