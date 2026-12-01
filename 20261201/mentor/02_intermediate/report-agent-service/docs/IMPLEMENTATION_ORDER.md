# 구현 순서

D32-I02-01 | app/schemas/tool_inputs.py | 제목 검색어의 제한 타입을 지정하세요.
D32-I02-02 | app/schemas/tool_inputs.py | 상세 조회 ID 타입을 지정하세요.
D32-I02-03 | app/schemas/tool_inputs.py | 제목 조회 최대 건수를 제한하세요.
D32-I03-01 | app/tools/title_tool.py | 제목 검색의 조회 상한을 전달하세요.
D32-I03-02 | app/tools/detail_tool.py | 상세 조회 ID를 전달하세요.
D32-I03-03 | app/tools/count_tool.py | API Category를 집계 함수에 전달하세요.
D32-I03-04 | app/db/repository.py | 제목 SQL의 Category bind parameter를 연결하세요.
D32-I04-01 | app/agent.py | 제목 검색 Tool Factory를 등록하세요.
D32-I04-02 | app/agent.py | 상세 조회 Tool Factory를 등록하세요.
D32-I04-03 | app/agent.py | 집계 Tool Factory를 등록하세요.
D32-I05-01 | tools/verify.py | 선행 검색 첫 ID를 추출하세요.
D32-I05-02 | tools/verify.py | 후속 상세 조회의 ID를 대조하세요.
D32-I05-03 | tools/verify.py | 반복 검색 대상 변경을 검사하세요.
D32-I06-01 | tools/verify.py | Tool 호출 예약 수와 상한을 비교하세요.
D32-I06-02 | tools/verify.py | Model 호출 예약 수와 상한을 비교하세요.
D32-I06-03 | tools/verify.py | 사용량 보고 수와 Model 예약 수를 비교하세요.
D32-I07-01 | app/api/agent.py | Agent Service에 현재 요청과 Meter를 전달하세요.
D32-I07-02 | app/api/agent.py | 검증된 Agent 결과를 반환하세요.
D32-I07-03 | app/api/agent.py | 요청별 독립 Meter를 생성하세요.
D32-I08-01 | tools/verify.py | HTTP 200과 별도로 업무 완료 상태를 검사하세요.
D32-I08-02 | tools/verify.py | 필요한 Tool 실행을 검사하세요.
D32-I08-03 | tools/verify.py | 실제 인용 보고서 ID를 검사하세요.
