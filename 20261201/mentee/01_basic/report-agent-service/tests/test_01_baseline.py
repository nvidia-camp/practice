from pathlib import Path
import ast
import json

def test_baseline_isolated():
    root=Path(__file__).resolve().parents[1];base=root.parents[1]/'baseline_day31'
    assert (base/'app/agent.py').exists()
    assert 'make_title_search_tool' not in (base/'app/agent.py').read_text(encoding='utf-8')
    assert (base/'tools/baseline_live.py').exists()

def test_manifest_and_source_syntax():
    root=Path(__file__).resolve().parents[1]
    manifest=json.loads((root/'docs/todo_map.json').read_text(encoding='utf-8'))
    assert len({x['id'] for x in manifest})==len(manifest)
    assert all((root/x['file']).exists() for x in manifest)
    for p in (root/'app').rglob('*.py'):
        ast.parse(p.read_text(encoding='utf-8'))

def test_env_example_only():
    root=Path(__file__).resolve().parents[1]
    assert 'OPENAI_API_KEY=' in (root/'.env.example').read_text(encoding='utf-8')
    assert 'outputs/*' in (root/'.gitignore').read_text(encoding='utf-8')
