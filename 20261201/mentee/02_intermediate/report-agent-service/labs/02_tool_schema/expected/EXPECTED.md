# 실습 02 완료 기준

- 파일: lab_02_fixture.json
- 검사: TitleSearchInput: 빈 문자열·101자·limit=0/6·bool·추가 SQL 필드 거절. DetailInput: 양의 bigint ID만 허용. Fixture 테스트의 passed는 Live 성공과 별개.
- 주의: Pydantic으로 업무 인수 검사. InjectedToolCallId는 SDK에서 주입하므로 모델 업무 입력 Schema에 노출하지 않는다.

실제 데이터 수치·자연어 답변은 고정하지 않는다. Fixture mode와 live mode를 구분하고 skip/failed/incomplete를 완료로 인정하지 않는다.

## 재검수 추가
Pydantic 및 SDK 공개 Schema를 `outputs/tool_schemas.json`으로 확인. SDK 미설치이면 검사 미완료이며 Pydantic 계약만 기록합니다.
