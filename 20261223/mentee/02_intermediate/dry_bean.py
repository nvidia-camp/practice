"""난이도 폴더의 Git Bash에서 실행합니다. 수신, 오프라인 예행연습, 전달 파일 검사."""
import argparse
from common.transfer import *

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('step',choices=['receive','preview','verify'])
    p.add_argument('--day21',type=Path,help='12/21 난이도 폴더 또는 handoff 폴더')
    args=p.parse_args()
    if args.step=='receive':
        receive(args.day21 or os.getenv('DAY21_LEVEL'))
        return
    require(not args.day21,'--day21은 receive 단계에서만 사용합니다.')
    c=read_config(ROOT/'project.drybean.json')
    require(c.get('bean'),'전용 project.drybean.json 설정을 확인하세요.')
    root=ROOT/'outputs/dry_bean_preview'
    root.mkdir(parents=True,exist_ok=True)
    marker=root/'latest.json'
    if args.step=='preview':
        write_json(marker,{'status':'pending'})
    rows,audit=module(3,'transformer').prepare(c)
    if args.step=='preview':
        q=module(7,'validator').quality_report(rows,audit)
        require(q['technical_complete'] is False and q['db_status']=='not_run','파일 확인 범위 오류')
        out=Path(tempfile.mkdtemp(dir=root,prefix='preview_'))
        write_json(out/'quality_report.json',q)
        write_json(out/'input_audit.json',audit)
        day28(out,rows['structured_records'],c,audit,'offline_preview')
        write_json(marker,{'status':'offline_preview','folder':out.name,'manifest_sha256':sha(out/'day28/day28_manifest.json')})
    link=read_json(marker)
    require(link['status']=='offline_preview','최근 예행연습 미완료')
    target=inside(root,link['folder'])/'day28'
    require(sha(target/'day28_manifest.json')==link['manifest_sha256'],'인계 명세 변경')
    check_day28(target,'offline_preview',audit)
    print('오프라인 예행연습 · DB/E5 not_run · 13,611행 → 검토용 13,543행 × 17열 · training_approved=false')
    print(target.relative_to(ROOT))

if __name__=='__main__':
    try:
        main()
    except Exception as error:
        print('Dry Bean 확인 중단 ·',str(error)[:320] if type(error) in (ValueError,NotImplementedError) else type(error).__name__)
        print('난이도 폴더, 12/21 전달 기록, 현재 교시의 TODO와 실행 순서를 확인하세요.')
        raise SystemExit(1)
