"""v2 회귀검사: 실제 입력/파일 및 검증 함수. DB/E5 실행을 대체하지 않는다.
일부 검사에는 스키마/통계 오류를 재현하는 작은 fixture만 사용한다.
"""
import copy, shutil, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.database import *
from common.config import module
tr=module(3,'transformer'); val=module(7,'validator'); pipe=module(8,'pipeline')

class RegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=read_config(ROOT/'project.json');cls.rows,cls.audit=tr.prepare(cls.config)

    def test_mapping_fingerprint(self):
        # 실제 매핑 전체가 audit fingerprint와 일치해야 한다.
        self.assertEqual(self.audit['mapped_payload_sha256'],digest(self.rows))
        changed=copy.deepcopy(self.rows);changed['document_chunks'][0]['text']+='x'
        self.assertNotEqual(digest(changed),self.audit['mapped_payload_sha256'])

    def test_mapping_version(self):
        # 같은 실제 CSV/원천이지만 서로 다른 Mapping 규격인 경우 구분한다.
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'mapping.json'; raw=read_csv(Path(self.config['structured'])/'processed.csv')
            fields={k:('int' if k in ('sample_id','target') else 'str' if k=='species' else 'float') for k in raw[0]}
            m={'id_field':'sample_id','fields':fields};write_json(p,m)
            c={**self.config,'structured_mode':'mapped','structured_mapping':str(p)}
            r,a=tr.prepare(c);self.assertEqual(len(r['structured_records']),150)
            self.assertEqual(a['mapping_sha256'],sha(p));m['version']='changed';write_json(p,m)
            r2,a2=tr.prepare(c);self.assertEqual(a['counts'],a2['counts']);self.assertNotEqual(a['mapped_payload_sha256'],a2['mapped_payload_sha256']);self.assertNotEqual(a,a2)

    def test_duplicate_original_chunk_id(self):
        with tempfile.TemporaryDirectory() as t:
            u=Path(t)/'u';shutil.copytree(self.config['unstructured'],u);p=u/'chunks.jsonl';chunks=read_jsonl(p);chunks[1]['chunk_id']=chunks[0]['chunk_id'];p.write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in chunks),encoding='utf-8');m=read_json(u/'preprocessing_manifest.json');m['outputs']['chunks.jsonl']=sha(p);write_json(u/'preprocessing_manifest.json',m)
            with self.assertRaisesRegex(ValueError,'원천 Chunk ID'): tr.prepare({**self.config,'unstructured':str(u)})

    def test_bad_original_chunk_id(self):
        with tempfile.TemporaryDirectory() as t:
            u=Path(t)/'u';shutil.copytree(self.config['unstructured'],u);p=u/'chunks.jsonl';chunks=read_jsonl(p);chunks[0]['chunk_id']='bad';p.write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in chunks),encoding='utf-8');m=read_json(u/'preprocessing_manifest.json');m['outputs']['chunks.jsonl']=sha(p);write_json(u/'preprocessing_manifest.json',m)
            with self.assertRaisesRegex(ValueError,'원천 Chunk ID'): tr.prepare({**self.config,'unstructured':str(u)})

    def test_absolute_manifest_path(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaisesRegex(ValueError,'상대경로'): inside(t,Path(t)/'x')

    def test_empty_export_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t);write_json(f/'dataset_manifest.json',{'quality_status':'review_required','training_approved':False,'input_audit':self.audit,'image_assets':self.rows['image_assets'],'files':{}})
            with self.assertRaises(ValueError): pipe.verify_export(f)

    def test_missing_required_export_file(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t);p=f/'iris_candidate.csv';p.write_text('target\n0\n');write_json(f/'dataset_manifest.json',{'quality_status':'review_required','training_approved':False,'input_audit':self.audit,'image_assets':self.rows['image_assets'],'files':{p.name:sha(p)}})
            with self.assertRaisesRegex(ValueError,'필수 전달 파일'): pipe.verify_export(f)

    def test_export_content_roundtrip_fixture(self):
        # 파일 형식/해시 검사 단위 테스트만 수행. DB/E5 성공을 뜻하지 않음. 임시 폴더 삭제.
        with tempfile.TemporaryDirectory() as t:
            out=Path(t);f=pipe.export_review(out,self.rows,self.config,self.audit,{'technical_complete':True},'unit_test_only');self.assertTrue(pipe.verify_export(f))
            (f/'extra.txt').write_text('unexpected')
            with self.assertRaisesRegex(ValueError,'실제 전달 파일 목록'): pipe.verify_export(f)

    def test_stats_foreign_run(self):
        s={'attempted':1,'inserted':1,'skipped':0}
        with self.assertRaisesRegex(ValueError,'다른 실행 ID'): val.verify_run_stats({'run_id':'one','stats':{'x':s},'evidence':[{'run_id':'two','table_name':'x',**s}]})

    def test_stats_duplicate(self):
        s={'attempted':1,'inserted':1,'skipped':0};e={'run_id':'one','table_name':'x',**s}
        with self.assertRaisesRegex(ValueError,'중복'): val.verify_run_stats({'run_id':'one','stats':{'x':s},'evidence':[e,e]})

    def test_stats_valid(self):
        s={'attempted':1,'inserted':1,'skipped':0};e={'run_id':'one','table_name':'x',**s};self.assertTrue(val.verify_run_stats({'run_id':'one','stats':{'x':s},'evidence':[e]}))

    def test_stats_negative(self):
        s={'attempted':1,'inserted':-1,'skipped':2};e={'run_id':'one','table_name':'x',**s}
        with self.assertRaisesRegex(ValueError,'적재 건수'): val.verify_run_stats({'run_id':'one','stats':{'x':s},'evidence':[e]})

    def schema_fixture(self):
        inv=[]
        for table,desc in COLUMN_CONTRACT.items():
            for item in desc.split():
                name,typ=item.split(':');inv.append({'table':table,'column':name,'udt':typ.rstrip('?'),'nullable':'YES' if typ.endswith('?') else 'NO'})
        cons=[(t,'p',True,list(k),None,None,[]) for t,k in PK_CONTRACT.items()]+[(t,'f',True,list(k),'day04_lab',parent,list(pk)) for t,k,parent,pk in FK_CONTRACT]
        return inv,cons

    def test_schema_valid_fixture(self):
        inv,cons=self.schema_fixture();self.assertTrue(verify_schema_contract(inv,cons))

    def test_schema_incompatible_type_fixture(self):
        inv,cons=self.schema_fixture();next(r for r in inv if r['table']=='iris_records' and r['column']=='sample_id')['udt']='text'
        with self.assertRaisesRegex(ValueError,'컬럼 규격'): verify_schema_contract(inv,cons)

    def test_schema_composite_pk_fixture(self):
        inv,cons=self.schema_fixture();i=next(i for i,r in enumerate(cons) if r[0]=='chunk_embeddings' and r[1]=='p');cons[i]=('chunk_embeddings','p',True,['chunk_id'],None,None,[])
        with self.assertRaisesRegex(ValueError,'PK 컬럼'): verify_schema_contract(inv,cons)

    def test_schema_wrong_fk_fixture(self):
        inv,cons=self.schema_fixture();i=next(i for i,r in enumerate(cons) if r[0]=='chunk_embeddings' and r[1]=='f');r=cons[i];cons[i]=(r[0],r[1],r[2],r[3],'other_schema',r[5],r[6])
        with self.assertRaisesRegex(ValueError,'FK 컬럼'): verify_schema_contract(inv,cons)

    def test_schema_invalid_fk_fixture(self):
        inv,cons=self.schema_fixture();i=next(i for i,r in enumerate(cons) if r[1]=='f');r=cons[i];cons[i]=(r[0],r[1],False,*r[3:])
        with self.assertRaisesRegex(ValueError,'FK 컬럼'): verify_schema_contract(inv,cons)

if __name__=='__main__': unittest.main(verbosity=2)
