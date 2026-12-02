# 실습 04 · AI-assisted Development 계획
기본필수 / mentor 정답

기능은 모든 난이도가 동일하다. UI는 AI 업무 창구로 단순하게 구성한다.

## 수행
1. 03에서 작성한 시나리오·Wireframe을 읽고 `prompts/requirements.md`를 자신의 요구사항으로 보완한다.
2. `prompts/context.json`(실제 스키마), `docs/API_CONTRACT.md`, `prompts/plan.md`, `prompts/build.md`를 AI Tool에 전달한다. 실제 `.env`, DB 데이터, outputs, 원본 업무 로그는 전달하지 않는다.
3. 먼저 AI에게 변경 계획만 요청한다. 계획이 맞는지 확인한다. 제공된 화면·DOM renderer는 유지하고 05/06의 세 함수만 완성한다. 요구사항에 따라 배치/문구를 소폭 조정해도 된다.
4. 승인: HTML/CSS/JS만 수정. 새 Backend, React/npm, 패키지 설치, 유료 호출, DB 자동 변경 요청 금지. 03/04는 설계 단계로 Live 실행하지 않는다.

## 완료 조건
변경 파일, 함수 역할, API 매핑, 실제 성공/실패 검사 조건을 기록한다. AI가 완료라고 주장하는 것만으로 서비스 성공이 아니다.

## 실행 명령 (프로젝트 루트)
```bash
python -m tools.run_lab 04
```

## 강사용 시연 포인트
정답 함수의 주석을 사용해 입력→호출→출력의 이유를 설명한다. 자동 검증이 확인한 것과 실제 브라우저 수동 확인을 구분하고, 유료 모델/DB 실패를 성공으로 강제하지 않는다.
