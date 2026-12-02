# 실습 03 · User Scenario & UI/UX Design
기본필수 / mentor 정답

기능은 모든 난이도가 동일하다. UI는 AI 업무 창구로 단순하게 구성한다.

## 설계 산출물 (코드 생성 전에 수행)
User Scenario → User Flow → Information Architecture → Wireframe → API Mapping. UI는 핵심 기능을 찾는 창구이며 별도 디자인 기술을 배우는 시간이 아니다.

기본 Persona: 개발자(보고서 등록·수정), 연구원(제목 검색·RAG·출처), 관리자(유형별 집계·Agent). 실제 사용자 조사가 아닌 교육용 가정이다. `reports/review.md`에 아래 시나리오 1개 이상 작성한다.
- 사용자/상황/목적/정상 흐름/실패 흐름/완료 기준
- 예: 개발자가 신규 일일업무보고서 등록 → pending 확인 → 인덱싱 → ready → AI 질문. 실패 시 저장된 원본을 유지하고 인덱싱 오류 안내.
- 메뉴: 보고서 관리(목록·등록·상세·수정·삭제·인덱싱), RAG/AI Agent(질문·답변·출처·Trace·Tool Results).
- Wireframe은 손그림·텍스트 상자·간단한 표 중 하나. 고급 디자인 툴 도입 불필요.

## 완료 조건
정상 흐름과 적어도 하나의 실패/복구 흐름을 설명한다. 각 사용자 행동을 `docs/API_CONTRACT.md`의 Endpoint에 매핑한다. 자동 검사는 API 계약만 확인하며 설계 품질은 강사가 검토한다. 03은 --live 없음.

## 실행 명령 (프로젝트 루트)
```bash
python -m tools.run_lab 03
```

## 강사용 시연 포인트
정답 함수의 주석을 사용해 입력→호출→출력의 이유를 설명한다. 자동 검증이 확인한 것과 실제 브라우저 수동 확인을 구분하고, 유료 모델/DB 실패를 성공으로 강제하지 않는다.
