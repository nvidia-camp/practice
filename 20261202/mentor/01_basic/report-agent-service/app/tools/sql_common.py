"""공통 실행 경계. 실제 SQL, 인수, 반환 결과를 분리한다."""
import json
from time import perf_counter
from langchain_core.tools import ToolException
from pydantic import ValidationError
from app.schemas.tools import INPUTS
from app.services.validator import check_tool_output, check_sql_scope
from app.services.errors import ServiceError


# [Tool 공통] 입력/업무 범위/실행 결과 계약을 검사하고 Ledger에 실제 결과를 기록한다.
def execute_sql_tool(name, supplied, call_id, scope, meter, read):
    # 본문 진입 시도 수. Schema 단계에서 거절된 호출과 성공 SQL 수는 다르다.
    meter.reserve('tool')
    try:
        args = INPUTS[name].model_validate(supplied).model_dump()
        if not scope.allows(name, args):
            raise ValueError()
    except (ValidationError, ValueError):
        raise ToolException('invalid_input') from None
    try:
        start = perf_counter()
        result = check_tool_output(name, read(args, scope.category))
        meter.record(name, start)
        check_sql_scope(name, result, args, scope.category)
        # 검증을 통과한 실제 결과만 Ledger에 저장한다.
        meter.save_tool(call_id, name, result, {'requested': args, 'category': scope.category})
        return json.dumps(result, ensure_ascii=False)
    except ServiceError as exc:
        meter.fatal = exc
        raise
