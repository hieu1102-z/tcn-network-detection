from contextlib import closing, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from scripts.split_feasibility import candidate_intervals, eligibility, main


class SplitFeasibilityTests(unittest.TestCase):
    def test_history_resets_at_block_and_gap(self):
        rows=[(1,'day','host',block,block*100+i,i,0,'train')
              for block in range(2) for i in range(4)]
        valid,short,long=eligibility(rows,4,20,20)
        self.assertEqual(valid['train',0],2)
        self.assertEqual(short['train',0],6)
        self.assertEqual(long['train',0],0)
        blocks=candidate_intervals(0,29,10,1)
        self.assertEqual([b[1] for b in blocks],['validation','test','train'])
        self.assertEqual([b[2:] for b in blocks],[(0,10),(10,20),(20,30)])

    def test_read_only_end_to_end_and_duplicate_purge(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);run=root/'run';run.mkdir()
            config=dict(sequence_length=4,session_gap_seconds=25,horizon_seconds=60,seed=42)
            (run/'run_config.json').write_text(json.dumps(config),encoding='utf-8')
            (run/'label_mapping.json').write_text(json.dumps({'label_to_id':{'BENIGN':0}}),encoding='utf-8')
            path=run/'windows_manifest.sqlite'
            with closing(sqlite3.connect(path)) as db:
                db.executescript('''CREATE TABLE sources(id INTEGER PRIMARY KEY,path TEXT,hash TEXT);
                    INSERT INTO sources VALUES (1,'flows.csv','source-hash');
                    CREATE TABLE flows(id INTEGER PRIMARY KEY,source INTEGER,record INTEGER,
                       capture TEXT,host TEXT,start INTEGER,end INTEGER,resolution INTEGER,
                       y INTEGER,fingerprint BLOB,split TEXT);''')
                for i in range(540):
                    # Same predictor group in every block must be purged across splits.
                    fingerprint=b'repeated' if i%60==30 else hashlib.sha256(str(i).encode()).digest()
                    split='train' if i<378 else 'validation' if i<459 else 'test'
                    db.execute('INSERT INTO flows VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                               (i+1,1,i,'capture','host',i*10_000_000,i*10_000_000,1_000_000,0,fingerprint,split))
                db.commit()
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            out=root/'report'
            with redirect_stdout(io.StringIO()):
                main(['--run-dir',str(run),'--output-dir',str(out),'--sequence-length','3','--block-minutes','1','10','--min-targets','1','--min-free-gib','0'])
            report=json.loads((out/'report.json').read_text(encoding='utf-8'))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),digest)
            self.assertTrue(report['source_size_mtime_unchanged'])
            self.assertEqual(report['settings']['L'],3)
            self.assertEqual(json.loads((run/'run_config.json').read_text())['sequence_length'],4)
            empty=report['candidates'][1]
            self.assertGreater(empty['empty_blocks_after_embargo'],0)
            self.assertEqual(sum(empty['eligible_windows'].values()),0)
            candidate=report['candidates'][2]
            self.assertGreater(candidate['cross_split_duplicate_rows_removed'],0)
            self.assertTrue(candidate['all_classes_min_support_gate'])
            self.assertTrue((out/'candidate_support.csv').exists())
            self.assertTrue((out/'class_host_time.csv').exists())
            self.assertFalse(list(out.glob('work-*')))


if __name__=='__main__':
    unittest.main()
