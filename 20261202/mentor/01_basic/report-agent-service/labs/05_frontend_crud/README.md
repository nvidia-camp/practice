# 실습 05 · Frontend & CRUD API Integration
기본필수 / mentor 정답

기능은 모든 난이도가 동일하다. UI는 AI 업무 창구로 단순하게 구성한다.

## 수행
`app/static/index.html`은 화면, `styles.css`는 기본 배치, `app.js`는 동작이다. 이미 제공한 단순 UI shell을 활용한다. 멘티는 AI Tool을 사용하여 `app.js`의 **D33-UI-01 requestJSON**, **D33-UI-02 collectDraft** 두 함수를 완성한다. TODO/NotImplemented 자리 표시자를 제거하되 나머지 로직은 유지한다. `prompts/build.md` 참고.

1. `python -m tools.check_changes`로 보호 파일 확인.
2. server A 재시작 후 브라우저에서 보고서 목록/신규 등록/상세/수정/삭제/인덱싱 버튼을 확인한다. 쓰기는 자기 프로젝트 실습 데이터만. 페이지의 제목/유형 필터도 확인한다. **일단 작성한 보고서는 07에서 사용하고 정리해도 된다.**
3. F12 → Network: GET/POST/PUT/DELETE Method, URL, JSON Payload, HTTP Status, Response 확인. `source_id`·SQL·LLM key를 브라우저에서 생성하지 않는다.
4. 아래 자동 Live 명령은 정적 파일과 실제 목록 조회만 검사한다. 직접 화면에서 등록·수정·삭제의 성공/실패를 확인한다. `requestJSON`은 HTTP 오류와 JSON 오류·네트워크 오류를 구분하고 자동 재시도하지 않는다.

## 완료 조건
보고서 관리 화면에서 실제 저장 결과를 확인하고, 수정 시 pending/false 및 stale revision 충돌을 확인한다. 동일 Origin과 UI 표시를 직접 확인한다. 디자인 자체로 채점하지 않는다.

## 실행 명령 (프로젝트 루트)
```bash
python -m tools.run_lab 05
python -m tools.run_lab 05 --live
```

## 강사용 시연 포인트
정답 함수의 주석을 사용해 입력→호출→출력의 이유를 설명한다. 자동 검증이 확인한 것과 실제 브라우저 수동 확인을 구분하고, 유료 모델/DB 실패를 성공으로 강제하지 않는다.
