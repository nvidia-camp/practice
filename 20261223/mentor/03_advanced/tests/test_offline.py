"""파일/알고리즘 검증. E5·PostgreSQL의 실제 실행 테스트가 아니다.
합성 수학 벡터는 검증 함수의 오류 검사에만 사용하며 실제 출력으로 저장하지 않는다.
실행: python -m unittest discover -s tests -p 'test_offline.py' -v
"""
from pathlib import Path
import sys,tempfile,unittest,copy,shutil,os,json,csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.storage import *
from common.config import ROOT,module
import numpy as np
tr=module(3,'transformer'); ex=module(1,'extractor'); inc=module(6,'incremental_loader'); val=module(7,'validator'); enc=module(4,'embedding'); pipe=module(8,'pipeline')

class OfflineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=read_config(ROOT/'project.json');cls.rows,cls.audit=tr.prepare(cls.config)

    def test_01_default_counts(self):
        self.assertEqual(self.audit['counts'],{'source_files':5,'iris_records':150,'document_records':59,'document_chunks':427,'pdf_table_rows':41,'excel_records':150,'image_assets':1,'structured_records':0})
    def test_02_class_counts(self): self.assertEqual(self.audit['class_counts'],{'setosa':50,'versicolor':50,'virginica':50})
    def test_03_source_chunks(self): self.assertEqual(sorted(self.audit['chunks_by_source'].values()),[1,426])
    def test_04_source_integrity(self):
        _,_,sm,um,cat,_=ex.check_bundle(self.config)
        self.assertEqual(sha(get_source_path(self.config,sm['source_sha256'],cat)),sm['source_sha256'])
        for r in um['sources']:
            if r.get('required'): self.assertEqual(sha(get_source_path(self.config,r['sha256'],cat)),r['sha256'])
    def test_05_key_stability(self): self.assertEqual(tr.prepare(self.config),(self.rows,self.audit))
    def test_06_file_quality(self):
        q=val.quality_report(self.rows,self.audit);self.assertFalse(q['technical_complete']);self.assertEqual(q['db_status'],'not_run');self.assertFalse(q['training_approved'])
        self.assertEqual(len(q['checks']),8)
    def test_07_duplicate_pk(self):
        r=copy.deepcopy(self.rows);r['iris_records'].append(r['iris_records'][0])
        with self.assertRaises(ValueError): val.validate_rows(r)
    def test_08_unknown_fk(self):
        r=copy.deepcopy(self.rows);c=r['document_chunks'][0];c['record_id']='missing';r['document_chunks'][0]=row_with_hash({k:v for k,v in c.items() if k!='payload_sha256'})
        with self.assertRaises(ValueError): val.validate_rows(r)
    def test_09_offset_mismatch(self):
        r=copy.deepcopy(self.rows);c=r['document_chunks'][0];c['text']='invalid';r['document_chunks'][0]=row_with_hash({k:v for k,v in c.items() if k!='payload_sha256'})
        with self.assertRaises(ValueError): val.validate_rows(r)
    def test_10_hash_tamper(self):
        r=copy.deepcopy(self.rows);r['iris_records'][0]['target']=99
        with self.assertRaises(ValueError): val.validate_rows(r)
    def test_11_plan(self):
        p=inc.plan_incremental(self.rows);self.assertEqual([r['insert_candidate'] for r in p],[426,1,0]);self.assertEqual([r['skip_candidate'] for r in p],[0,426,427]);self.assertEqual(p[-1]['total_after'],427)
    def test_12_replay_reject(self):
        with self.assertRaises(ValueError): inc.assert_replay({'stats':{'x':{'attempted':2,'inserted':1,'skipped':1}}})
    def test_13_replay_accept(self): self.assertTrue(inc.assert_replay({'stats':{'x':{'attempted':2,'inserted':0,'skipped':2}}},{'stats':{'attempted':1,'inserted':0,'skipped':1},'encoded':0}))
    def test_14_change_policy(self): self.assertEqual(inc.change_policy({'model_key':'a'},{'model_key':'b'}),{'changed':['model_key'],'action':'new_version_review','delete_old':False})
    def test_15_path_escape(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError): inside(t,'../outside')
    def test_16_missing_file(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError): check_hashes(t,{'absent':'0'*64})
    def test_17_modified_manifest_file(self):
        with tempfile.TemporaryDirectory(prefix='한글 space ') as t:
            root=Path(t);shutil.copytree(self.config['structured'],root/'structured');p=root/'structured/processed.csv';p.write_bytes(p.read_bytes()+b'\n')
            c={**self.config,'structured':str(root/'structured')}
            with self.assertRaises(ValueError): tr.prepare(c)
    def test_18_wrong_source_hash(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'wrong.csv';p.write_text('wrong');h=self.rows['iris_records'][0]['source_sha256'];c={**self.config,'source_paths':{h:str(p)}}
            with self.assertRaises(ValueError): tr.prepare(c)
    def test_19_own_path(self):
        with tempfile.TemporaryDirectory(prefix='한글 입력 ') as t:
            root=Path(t);catalog={r['sha256']:r for r in read_csv(Path(self.config['datasets_root'])/'metadata/dataset_catalog.csv')};paths={}
            for r in self.rows['source_files']:
                h=r['source_sha256'];p=get_source_path(self.config,h,catalog);q=root/p.name;shutil.copy2(p,q);paths[h]=str(q)
            self.assertEqual(tr.prepare({**self.config,'source_paths':paths}),(self.rows,self.audit))
    def test_20_unsupported_mapping(self):
        with self.assertRaises(ValueError): tr.prepare({**self.config,'structured_mode':'mapped','structured_mapping':None})
    def test_21_invalid_mapping_header(self):
        with tempfile.TemporaryDirectory() as t:
            m=Path(t)/'mapping.json';write_json(m,{'id_field':'id','fields':{'id':'int'}})
            with self.assertRaises(ValueError): tr.prepare({**self.config,'structured_mode':'mapped','structured_mapping':str(m)})
    def test_22_vector_shape_fixture(self):
        with self.assertRaises(ValueError): enc.validate_vectors(np.ones((2,3),dtype=np.float32),2)
    def test_23_vector_nan_fixture(self):
        x=np.zeros((1,DIM),dtype=np.float32);x[0,0]=float('nan')
        with self.assertRaises(ValueError): enc.validate_vectors(x,1)
    def test_24_vector_norm_fixture(self):
        with self.assertRaises(ValueError): enc.validate_vectors(np.zeros((1,DIM),dtype=np.float32),1)
        x=np.zeros((1,DIM),dtype=np.float32);x[0,0]=1.;self.assertEqual(enc.validate_vectors(x,1).tolist(),[1.])
    def test_25_no_export_without_db(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError): pipe.export_review(Path(t),self.rows,self.config,self.audit,{'technical_complete':False},'unused')
            self.assertFalse((Path(t)/'export_review').exists())
    def test_26_sql_evidence_mismatch(self):
        with self.assertRaises(ValueError): val.verify_run_stats({'evidence':[],'stats':{'x':{'attempted':1,'inserted':1,'skipped':0}}})
    def test_27_json_numeric(self):
        self.assertTrue(val.same_value({'x':1.0},{'x':1}));self.assertFalse(val.same_value({'x':True},{'x':1}))
    def test_28_collection_status(self): self.assertEqual(self.audit['collection_status'],{'not_run':2,'success':2})
    def test_29_version_string(self): self.assertEqual(self.rows['pdf_table_rows'][0]['biber_version'],'2.20')
    def test_30_label_status(self): self.assertEqual(self.rows['image_assets'][0]['review_status'],'review_required')
    def test_31_duplicate_group(self):
        groups=Counter(digest([r[k] for k in MEAS]) for r in self.rows['iris_records']);self.assertEqual(sum(v for v in groups.values() if v>1),2)
    def test_32_token_length_reject_fixture(self):
        # Token count contract fixture only; encode() must stop before any fake inference.
        class TooLong:
            max_seq_length=2
            def tokenizer(self,*args,**kwargs): return {'input_ids':[0,1,2]}
            def encode(self,*a,**k): raise AssertionError('truncated input was encoded')
        with self.assertRaises(ValueError): enc.encode(TooLong(),['text'],'passage: ')
    def test_33_label_path(self): self.assertEqual(self.rows['image_assets'][0]['shape'],[224,224,3])
    def test_34_no_nul(self): self.assertTrue(contains_nul({'v':['a\x00b']}));self.assertFalse(contains_nul({'v':['ab']}))
    def test_35_sql_guard_contract(self):
        s=(ROOT/'sql/schema.sql').read_text();self.assertIn("current_database() <> 'day04_etl'",s);self.assertIn('public.vector(384)',s);self.assertNotIn('DROP SCHEMA',s.upper());self.assertIn('PRIMARY KEY(chunk_id,model_key)',s)
    def test_36_missing_rights(self):
        from common.database import require_rights
        with self.assertRaises(ValueError): require_rights(False)

if __name__=='__main__': unittest.main(verbosity=2)
