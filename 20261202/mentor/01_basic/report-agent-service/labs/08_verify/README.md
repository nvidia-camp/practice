# 실습 08 · Testing & Project Readiness
기본필수 / mentor 정답

기능은 모든 난이도가 동일하다. UI는 AI 업무 창구로 단순하게 구성한다.

## 수행
1. `python -m tools.run_lab 08`로 전체 pytest를 수행한다. skipped는 통과가 아니라 미검증이다. TODO 및 UI 연동을 완성한 후 실행한다.
2. 실제 기존 7개 Agent 업무 T01~T07, 부재 ID T08, Direct RAG를 회귀 검증한다. 자동 Live 검증은 새 DB 쓰기를 수행하지 않으나 유료 LLM 호출이 여러 번 발생한다.
3. 01에서 저장한 `outputs/db_before.json`과 08의 `db_after.json`을 비교한다. 현재 실습 marker 범위 외 테이블의 row count/hash를 비교한다. 외부 동시 변경이면 실패 이유를 따로 기록한다. 기존 DB 전체가 불변이어야 한다는 의미가 아니다.
4. 실제 UI와 HTTP, DB, 모델 검증 결과를 구분하여 `reports/review.md`에 제출한다. 민감정보를 제외한 실행 결과를 정리한다.

## 완료 조건
기능 체크, 실패 원인, 변경 파일, 재현 방법, 검증 결과, 미검증 범위를 남긴다. 운영 서비스 수준의 인증·인가·HTTPS·감사·동시성 전반은 별도 설계이다.

## 실행 명령 (프로젝트 루트)
```bash
python -m tools.run_lab 08
python -m tools.run_lab 08 --live --allow-paid-llm
```

## 강사용 시연 포인트
정답 함수의 주석을 사용해 입력→호출→출력의 이유를 설명한다. 자동 검증이 확인한 것과 실제 브라우저 수동 확인을 구분하고, 유료 모델/DB 실패를 성공으로 강제하지 않는다.
