# 구현 순서

D32-B02-01 | app/schemas/tool_inputs.py | 제목 검색어의 제한 타입을 지정하세요.
D32-B02-02 | app/schemas/tool_inputs.py | 상세 조회 ID 타입을 지정하세요.
D32-B03-01 | app/tools/title_tool.py | 제목 검색의 조회 상한을 전달하세요.
D32-B03-02 | app/tools/detail_tool.py | 상세 조회 ID를 전달하세요.
D32-B03-03 | app/tools/count_tool.py | API Category를 집계 함수에 전달하세요.
D32-B04-01 | app/agent.py | 제목 검색 Tool Factory를 등록하세요.
D32-B04-02 | app/agent.py | 상세 조회 Tool Factory를 등록하세요.
D32-B05-01 | tools/verify.py | 선행 검색 첫 ID를 추출하세요.
D32-B05-02 | tools/verify.py | 후속 상세 조회의 ID를 대조하세요.
D32-B06-01 | tools/verify.py | Tool 호출 예약 수와 상한을 비교하세요.
D32-B06-02 | tools/verify.py | Model 호출 예약 수와 상한을 비교하세요.
D32-B07-01 | app/api/agent.py | Agent Service에 현재 요청과 Meter를 전달하세요.
D32-B07-02 | app/api/agent.py | 검증된 Agent 결과를 반환하세요.
D32-B08-01 | tools/verify.py | HTTP 200과 별도로 업무 완료 상태를 검사하세요.
D32-B08-02 | tools/verify.py | 필요한 Tool 실행을 검사하세요.
