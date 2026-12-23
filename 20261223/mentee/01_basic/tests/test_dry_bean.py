"""원천을 고치지 않고 전달 명세, 열 순서, 중복과 정답 노출을 확인합니다."""
import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.transfer import *

class BeanTests(unittest.TestCase):
    def test_source_and_receipt(self):
        rec,manifest=validate_bundle(BUNDLE,'bundled')
        self.assertEqual(manifest['input_rows'],13611)
        self.assertFalse(rec['approved'])

    def test_early_reduction_rejected(self):
        sm=dict(input_rows=13611,processed_rows=13543,processed_columns=18)
        with self.assertRaises(ValueError):
            module(1,'bean_input').check_size(sm)

    def test_tracking_and_label_are_not_inputs(self):
        transform=module(3,'bean_mapping').measurements
        row=read_csv(BUNDLE/'drybean/processed.csv')[0]
        self.assertEqual(transform(row,FIELDS),transform(dict(row,sample_id='-1',Class='unseen'),FIELDS))
        self.assertEqual(len(transform(row,FIELDS)),16)

    def test_label_conflict_rejected(self):
        with self.assertRaises(ValueError):
            module(7,'bean_quality').check_pair({'Class':'A'},{'Class':'B'})

    def test_training_header_keeps_feature_order(self):
        columns=FIELDS.copy()
        header=module(8,'bean_export').header(columns)
        self.assertEqual(columns,FIELDS)
        self.assertEqual(header,FIELDS+['target'])

    def test_actual_pairs_and_candidate(self):
        cfg=read_config(ROOT/'project.json')
        cfg.update(structured=str(BUNDLE/'drybean'),structured_mapping=str(BUNDLE/MAP),
                   source_paths={SOURCE:str(BUNDLE/RAW)},structured_mode='mapped',bean=True,
                   receipt=dict(origin='bundled',handoff_sha256=sha(BUNDLE/'handoff.json'),
                                processed_sha256=sha(BUNDLE/'drybean/processed.csv')))
        rows,audit=module(3,'transformer').prepare(cfg)
        with tempfile.TemporaryDirectory() as t:
            folder=Path(t)
            day28(folder,rows['structured_records'],cfg,audit,'offline_preview')
            self.assertEqual(sha(folder/'day28/dry_bean.csv'),TRAIN)
            self.assertEqual(len(read_csv(folder/'day28/duplicate_pairs.csv')),68)
            with (folder/'day28/dry_bean.csv').open('ab') as f:
                f.write(b' ')
            with self.assertRaises(ValueError):
                check_day28(folder/'day28','offline_preview',audit)

    def test_broken_pointer_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            write_json(p/'latest.json',{'folder':'missing','sha256':'0'*64})
            with self.assertRaises(ValueError):
                location(p)

if __name__=='__main__':
    unittest.main()
