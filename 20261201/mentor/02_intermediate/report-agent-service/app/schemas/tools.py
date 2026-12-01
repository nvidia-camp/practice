"""LangChain SDK 어댑터: Tool Call ID는 모델 인수에 포함하지 않는다."""
from typing import Annotated
from langchain_core.tools import InjectedToolCallId
from app.schemas.tool_inputs import (RagInput, LookupInput, TitleSearchInput, DetailInput, CountInput, Keyword, INPUTS)

class RagToolInput(RagInput):
    tool_call_id: Annotated[str, InjectedToolCallId]

class LookupToolInput(LookupInput):
    tool_call_id: Annotated[str, InjectedToolCallId]

class TitleToolInput(TitleSearchInput):
    tool_call_id: Annotated[str, InjectedToolCallId]

class DetailToolInput(DetailInput):
    tool_call_id: Annotated[str, InjectedToolCallId]

class CountToolInput(CountInput):
    tool_call_id: Annotated[str, InjectedToolCallId]
