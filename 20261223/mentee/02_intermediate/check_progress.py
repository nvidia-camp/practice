"""현재 교시까지의 구현 위치와 문법만 검사한다. 실행 성공 여부는 별도로 확인한다."""
import argparse,ast,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--through',type=int,choices=range(1,9),default=8)
end=p.parse_args().through
tasks=json.loads((ROOT/'exercise_index.json').read_text(encoding='utf-8'))
errors=[]
for t in tasks:
    if t['period']>end:continue
    name=t['file']; tag=t['id']
    src=(ROOT/name).read_text(encoding='utf-8-sig')
    try:
        ast.parse(src)
        begin='# BEGIN '+tag
        finish='# END '+tag
        if src.count(begin)!=1 or src.count(finish)!=1:raise ValueError('번호 표식')
        block=src.split(begin,1)[1].split(finish,1)[0]
        if 'NotImplementedError' in block or not any(v.strip() not in ('','pass','...') and not v.strip().startswith('#') for v in block.splitlines()):
            raise ValueError('미완성')
    except (ValueError,SyntaxError) as exc:
        errors.append(f'{tag} · {name} · {exc}')
print(*errors,sep='\n')
print(f'{end}교시까지 확인할 위치 {len(errors)}곳 · 실제 동작과 문서는 별도로 점검합니다.')
raise SystemExit(int(bool(errors)))
