"""실제 SDK에 노출되는 Schema를 확인한다. 유료 호출 없음."""
import pytest
pytest.importorskip('langchain');pytest.importorskip('langchain_core')
from tools.schema_report import contract_schemas,sdk_schemas


def test_public_tool_schemas():
    public=sdk_schemas();declared=contract_schemas()
    assert set(public)==set(declared)
    for name,tool in public.items():
        assert tool['description']
        actual=tool['input'].get('properties',{})
        assert 'tool_call_id' not in actual
        assert set(actual)==set(declared[name]['input']['properties'])
