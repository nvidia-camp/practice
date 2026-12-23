"""Day02 실제 전달 폴더의 파일만 읽어 신뢰할 수 있는 경로로 연결한다."""
from common.config import ROOT, module
from common.storage import *
import shutil, tempfile
SOURCE='a9efa69741c6c5d95167c962a13da23a456f7e940402a5add12639790e01f714'
TRAIN='af60566fc5a311f15a3367484232f60efae463cff688e25faf7f3a99a3b14f89'
MAPPING='d081abd35e1028a50a6e1c68bd114df05cd11838bf2bfa11c5d7ccbc45bbc692'
SCHEMA='192275492dc784409728cfc1241cfd1a95a821327492bba442226b72dcb21022'
HOME=ROOT/'outputs/day21'
BUNDLE=ROOT.parent.parent/'previous_results/day02_drybean'
RAW='data/raw/own/Dry_Bean_Dataset.xlsx'
MAP='data/mapping.drybean.json'
FIELDS='Area Perimeter MajorAxisLength MinorAxisLength AspectRation Eccentricity ConvexArea EquivDiameter Extent Solidity roundness Compactness ShapeFactor1 ShapeFactor2 ShapeFactor3 ShapeFactor4'.split()
COUNTS={'BARBUNYA':1322,'BOMBAY':522,'CALI':1630,'DERMASON':3546,'HOROZ':1928,'SEKER':2027,'SIRA':2636}
ORDER=['sample_id',*FIELDS,'Class']
LABELS=dict(zip(ORDER,['int']+['float']*16+['str']))

def location(p):
    # 난이도 폴더를 주면 latest.json이 가리키는 단 하나의 성공 폴더를 사용한다.
    p=Path(p).expanduser().resolve()
    if (p/'handoff.json').is_file():
        return p
    if (p/'outputs/dry_bean').is_dir():
        p=p/'outputs/dry_bean'
    require((p/'latest.json').is_file(),'12/21 난이도 폴더 또는 handoff 폴더를 지정하세요. 동봉본으로 자동 전환하지 않습니다.')
    link=read_json(p/'latest.json')
    selected=inside(p,link['folder'])
    require((selected/'handoff.json').is_file() and sha(selected/'handoff.json')==link['sha256'],'12/21 latest와 handoff 기록 불일치')
    return selected

def validate_bundle(p,source):
    rec=read_json(p/'handoff.json')
    sm=read_json(p/'drybean/preprocessing_manifest.json')
    q=read_json(p/'drybean/quality_report.json')
    cfg=read_json(p/'project.drybean.json')
    # 전달받은 설정은 대조만 한다. 원천·매핑·전처리 결과는 묶음 안의 고정 경로로 찾는다.
    require(cfg['level'] in ('basic','intermediate','advanced') and cfg['structured_mode']=='mapped','12/21 전달 설정 확인')
    if source=='personal':
        require(cfg['level']==read_json(ROOT/'project.json')['level'],'12/21과 같은 난이도를 선택하세요.')
    for key,path in [('source_sha256',RAW),('manifest_sha256','drybean/preprocessing_manifest.json'),
                     ('processed_sha256','drybean/processed.csv'),('mapping_sha256',MAP),('project_sha256','project.drybean.json')]:
        require(sha(inside(p,path))==rec[key],'인계 파일 해시 불일치 · '+path)
    profile=rec['profile']
    require(rec['source_sha256']==profile['source_sha256']==sm['source_sha256']==q['source_sha256']==SOURCE,'UCI 원본 버전 불일치')
    require(rec['mapping_sha256']==MAPPING and list(read_json(p/MAP)['fields'].items())==list(LABELS.items()),'매핑표 열 또는 자료형 오류')
    require(profile['columns']==ORDER[1:] and profile['class_counts']==COUNTS and profile['rows']==13611 and profile['missing_cells']==0,'12/18 검사 결과 대조 실패')
    require(sm['schema_sha256']==SCHEMA and sm['stage']=='completed' and sm['delivery']=='review_only','처리 이력·스키마 확인')
    require(all(z['status']=='review_required' and z['approved'] is False for z in [sm,q,rec]),'검토용 승인 상태가 바뀌었습니다.')
    require(q['source_unchanged'] and q['duplicate_candidates']==136 and q['duplicate_excess']==68 and q['rejected_rows']==0,'12/21 후보 및 격리 기준 확인')
    require({'processed.csv','quality_report.json','duplicate_candidates.csv'} <= set(sm['files']),'12/21 필수 결과 누락')
    check_hashes(p/'drybean',sm['files'])
    module(1,'bean_input').check_size(sm)
    return rec,sm

def receive(path=None):
    origin='personal' if path else 'bundled'
    HOME.mkdir(parents=True,exist_ok=True)
    attempted=HOME/'latest.json'
    # 실패 시 이전 성공본을 새 입력으로 잘못 처리하지 않도록 마지막 시도를 먼저 표시한다.
    write_json(attempted,{'status':'pending','origin':origin})
    p=location(path or BUNDLE)
    rec,sm=validate_bundle(p,origin)
    target=Path(tempfile.mkdtemp(prefix='received_',dir=HOME))
    for name in ['handoff.json','project.drybean.json',MAP,RAW,'drybean/preprocessing_manifest.json',*('drybean/'+r for r in sm['files'])]:
        src=inside(p,name)
        dst=inside(target,name)
        dst.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,dst)
    validate_bundle(target,origin)
    write_json(attempted,{'folder':target.name,'status':'received','origin':origin,
                           'handoff_sha256':sha(target/'handoff.json'),'processed_sha256':rec['processed_sha256']})
    print('수신 완료 ·',origin,'· 13,611행 × 18열 ·',target.relative_to(ROOT))

def bind(config):
    marker=HOME/'latest.json'
    require(marker.is_file(),'먼저 python dry_bean.py receive를 실행하세요.')
    link=read_json(marker)
    require(link['status']=='received' and link['origin'] in ('personal','bundled'),'최근 수신 미완료. 경로를 확인하고 receive를 다시 실행하세요.')
    p=inside(HOME,link['folder'])
    require(sha(p/'handoff.json')==link['handoff_sha256'],'수신 후 인계 기록 변경')
    rec,sm=validate_bundle(p,link['origin'])
    require(link['processed_sha256']==rec['processed_sha256'],'수신 후 파일 변경')
    config.update(structured=str(p/'drybean'),structured_mapping=str(p/MAP),structured_mode='mapped',
                  source_paths={SOURCE:str(p/RAW)},receipt=link,bean=True)
    return config

def audit_mapping(rows,c):
    # 모든 행의 ID로 XLSX를 추적한다. 숫자 직렬화에서 생긴 미세한 오차만 허용한다.
    from openpyxl import load_workbook
    require(sha(c['structured_mapping'])==MAPPING,'Dry Bean 매핑표 불일치')
    raw=Path(c['source_paths'][SOURCE])
    require(sha(raw)==SOURCE,'Dry Bean 원본 불일치')
    book=load_workbook(raw,read_only=True,data_only=True)
    try:
        sheet=book['Dry_Beans_Dataset'].values
        require(list(next(sheet))==ORDER[1:],'원본 열 순서 오류')
        source=list(sheet)
    finally:
        book.close()
    require(len(source)==len(rows)==13611,'Dry Bean 13,611행을 보존하세요.')
    counts=Counter()
    for sid,(r,ref) in enumerate(zip(rows,source),1):
        v=r['values_json']
        require(r['source_sha256']==SOURCE and list(v)==ORDER and type(v['sample_id']) is int and v['sample_id']==sid,'식별자 또는 열 순서 오류')
        require(v['Class']==ref[-1],f'품종 불일치 · {sid}')
        x=module(3,'bean_mapping').measurements(v,FIELDS)
        require(type(x) is tuple and len(x)==16 and all(type(a) is float and a>0 and math.isfinite(a) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-14) for a,b in zip(x,ref[:-1])),f'측정값 또는 순서 불일치 · {sid}')
        counts[v['Class']]+=1
    require(counts==COUNTS,'품종 분포 오류')
    return source

def choose_rows(rows):
    first={}; kept=[]; pairs=[]
    for item in rows:
        v=item['values_json']
        sid=v['sample_id']
        key=module(3,'bean_mapping').measurements(v,FIELDS)
        if key not in first:
            first[key]=v
            kept.append(sid)
        else:
            prev=first[key]
            module(7,'bean_quality').check_pair(prev,v)
            pairs.append(dict(kept_sample_id=prev['sample_id'],excluded_sample_id=sid,**{'class':v['Class']},
                              kept_excel_row=prev['sample_id']+1,excluded_excel_row=sid+1))
    require(len(kept)==13543 and len(pairs)==68,'중복 처리 기준 확인')
    return kept,pairs

def day28(folder,rows,c,audit,mode):
    import io
    # 12/23 매핑 전 행을 원본과 대조한 뒤 선택된 ID의 원본 정밀도로 CSV를 쓴다.
    source=audit_mapping(rows,c)
    kept,pairs=choose_rows(rows)
    ids={int(r['sample_id']) for r in read_csv(Path(c['structured'])/'duplicate_candidates.csv')}
    require(ids=={pair[k] for pair in pairs for k in ('kept_sample_id','excluded_sample_id')},'12/21과 12/23 후보 ID가 다릅니다.')
    target=folder/'day28'
    target.mkdir()
    text=io.StringIO(newline='')
    writer=csv.writer(text,lineterminator='\n')
    header=module(8,'bean_export').header(FIELDS)
    require(header==[*FIELDS,'target'],'입력 16열과 target 순서를 확인하세요.')
    writer.writerow(header)
    for sid in kept:
        writer.writerow(source[sid-1])
    (target/'dry_bean.csv').write_bytes(text.getvalue().encode('utf-8-sig'))
    require(sha(target/'dry_bean.csv')==TRAIN,'12/28 CSV 값·순서가 기준과 다릅니다.')
    write_csv(target/'duplicate_pairs.csv',pairs,list(pairs[0]))
    shutil.copyfile(ROOT/'data/Dry_Bean_인계.md',target/'README.md')
    contract={'mode':mode,'quality_status':'review_required','training_approved':False,
        'source_sha256':SOURCE,'processed_sha256':c['receipt']['processed_sha256'],
        'day21_handoff_sha256':c['receipt']['handoff_sha256'],'input_origin':c['receipt']['origin'],
        'mapped_payload_sha256':audit['mapped_payload_sha256'],'input_rows':len(rows),
        'excluded_rows':len(pairs),'candidate_rows':len(kept),'features':FIELDS,'label':'target',
        'classes':dict(Counter(source[sid-1][-1] for sid in kept)),'policy':'same 16 features and same Class, keep lowest sample_id',
        'files':{f:sha(target/f) for f in ['dry_bean.csv','duplicate_pairs.csv','README.md']}}
    write_json(target/'day28_manifest.json',contract)
    check_day28(target,mode,audit)
    return ['day28/'+name for name in [*contract['files'],'day28_manifest.json']]

def check_day28(target,mode,audit):
    d=read_json(target/'day28_manifest.json')
    require(d['mode']==mode and d['quality_status']=='review_required' and d['training_approved'] is False,'수행 범위나 승인 상태 오류')
    require(d['mapped_payload_sha256']==audit['mapped_payload_sha256'] and d['day21_handoff_sha256']==audit['day21_handoff_sha256'] and d['source_sha256']==SOURCE,'원천·전달 기록 오류')
    require(d['candidate_rows']==13543 and d['input_rows']==13611 and d['excluded_rows']==68 and d['features']==FIELDS and d['label']=='target','후보 명세 오류')
    require(set(d['files'])=={'dry_bean.csv','duplicate_pairs.csv','README.md'} and d['files']['dry_bean.csv']==TRAIN,'학습 후보 파일 목록 오류')
    check_hashes(target,d['files'])
    pairs=read_csv(target/'duplicate_pairs.csv')
    require(len(pairs)==68 and len({r['excluded_sample_id'] for r in pairs})==68,'쌍 목록 확인')
    require(d['classes']==Counter(r['target'] for r in read_csv(target/'dry_bean.csv')),'후보 품종 수 불일치')
    return d
