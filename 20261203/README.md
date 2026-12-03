# Day34 Frontend AI 공통 실습 · static 교체형

2026-12-03 · 전원 공통 실습 (난이도 구분 없음)

```text
mentor/               # 강사용 정답
├── backend/           # 구현 완료
├── static/            # 공통 정답: index.html, styles.css, app.js
├── API_명세서.md
├── Wireframe.png
└── README.md
mentee/               # 수강생용
├── backend/           # mentor와 동일한 Backend
├── static/            # TODO: index.html, styles.css, app.js
├── API_명세서.md
├── Wireframe.png
└── README.md
```

- 각 폴더의 README를 먼저 읽는다. `cd backend` 후 `python -m app.main`으로 실행하고 `http://127.0.0.1:8000/`에 접속한다.
- 방식 01과 02는 같은 static 폴더를 사용한다. 방식 01 결과는 외부에 보관하고 방식 02의 파일로 교체한다.
- 정답을 확인할 때는 `mentor/static/`의 세 파일만 `mentee/static/`에 덮어쓴다. Backend와 데이터는 그대로 유지한다.
- 기존 API·DB·Service·Schema·실행 옵션·검증 코드는 보존했다. 서버 시작 파일 `backend/app/main.py`의 정적 파일 연결 경로만 변경했다.
- 기존 Day33 PostgreSQL 모드는 `--postgres`와 스키마 확인이 필요하다. 원본 전체 ZIP은 확보하지 못했으며 기존 Day33 강의에 내장된 실제 CRUD 소스를 추출·재구성한 복습 Backend이다. SQLite는 별도 대체 모드이다.
- 수강생에게는 mentee만 제공한다. 두 프로젝트를 동시에 실행하려면 별도 포트를 사용한다.
