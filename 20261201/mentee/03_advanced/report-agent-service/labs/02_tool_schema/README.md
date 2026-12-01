# 실습 02 — Tool Schema

프로젝트 루트에서 실행. 앞 단계 TODO를 완료하세요.

## 구현 위치
- D32-A02-01 · `app/schemas/tool_inputs.py`: 제목 검색어의 제한 타입을 지정하세요.
- D32-A02-02 · `app/schemas/tool_inputs.py`: 상세 조회 ID 타입을 지정하세요.
- D32-A02-03 · `app/schemas/tool_inputs.py`: 제목 조회 최대 건수를 제한하세요.
- D32-A02-04 · `app/schemas/tool_inputs.py`: 검색어 최대 길이를 지정하세요.

## 실행
```bash
python -m tools.run_lab 02
```
실제 실행에 실패하면 정상 완료로 기록하지 않습니다. Fixture 검사와 Live 실행은 별개입니다. `--report-id`, `--keyword`, `--missing-id`로 실제 DB에 맞게 조정합니다.

## 강의 대응
13페이지 · 10분.

## 실행 결과 확인
`outputs/lab_02_fixture.json`

TitleSearchInput: 빈 문자열·101자·limit=0/6·bool·추가 SQL 필드 거절. DetailInput: 양의 bigint ID만 허용. Fixture 테스트의 passed는 Live 성공과 별개.

## 현업 포인트
Pydantic으로 업무 인수 검사. InjectedToolCallId는 SDK에서 주입하므로 모델 업무 입력 Schema에 노출하지 않는다.

## 재검수 추가
Pydantic 및 SDK 공개 Schema를 `outputs/tool_schemas.json`으로 확인. SDK 미설치이면 검사 미완료이며 Pydantic 계약만 기록합니다.
