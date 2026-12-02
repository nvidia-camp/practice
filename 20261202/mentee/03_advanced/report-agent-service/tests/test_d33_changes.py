from tools.check_changes import ROOT,norm_main,inspect

def test_static_is_only_main_change():
    assert norm_main((ROOT/'app/main.py').read_text(encoding='utf-8'))==norm_main((ROOT/'docs/base_main.txt').read_text(encoding='utf-8'))

def test_modified_api_mount_not_accepted():
    base=(ROOT/'docs/base_main.txt').read_text(encoding='utf-8')
    assert norm_main(base)!=norm_main(base.replace('app.include_router(agent_router)','pass'))
