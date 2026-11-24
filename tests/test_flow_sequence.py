import csv
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
import tempfile
import unittest

import numpy as np

from src.preprocess import parse_args
from src.preprocessing import get_dataset
from src.preprocessing.flow_sequence import run, iter_window_batches, timestamp
from src.preprocessing.window_selection import allocate, select_windows
from types import SimpleNamespace


class FlowSequenceTests(unittest.TestCase):
    def test_balanced_contiguous_selection_is_label_blind(self):
        def selection(invert_labels=False):
            with closing(sqlite3.connect(':memory:')) as db:
                db.executescript('''CREATE TABLE flows(id INTEGER PRIMARY KEY,source INTEGER,
                    record INTEGER,capture TEXT,host TEXT,end INTEGER,y INTEGER,split TEXT);
                    CREATE TABLE windows(id INTEGER PRIMARY KEY,split TEXT,y INTEGER,target INTEGER,span INTEGER,history BLOB);
                    CREATE TABLE selected(flow INTEGER PRIMARY KEY,split TEXT,shard INTEGER,local_row INTEGER);''')
                for split in ('train','validation','test'):
                    for host in ('192.0.2.1','192.0.2.2','192.0.2.99'):
                        for t in range(60):
                            y=int(host=='192.0.2.99') ^ invert_labels
                            db.execute('INSERT INTO flows(source,record,capture,host,end,y,split) VALUES (?,?,?,?,?,?,?)',
                                       (1,t,'capture',host,t*1_000_000,y,split))
                args=SimpleNamespace(sequence_length=4,session_gap_seconds=2,horizon_seconds=4,
                                     selection_bin_seconds=10,selection_block_windows=4,seed=42)
                select_windows(db,args,[18,18,18],lambda:None)
                result=[]
                for split in ('train','validation','test'):
                    rows=db.execute('SELECT target,history FROM windows WHERE split=? ORDER BY target',(split,)).fetchall()
                    self.assertEqual(len(rows),18)
                    counts=db.execute('SELECT host,count(*) FROM windows w JOIN flows f ON f.id=w.target WHERE w.split=? GROUP BY host',(split,)).fetchall()
                    self.assertEqual([count for _,count in counts],[6,6,6])
                    bins=db.execute('SELECT count(DISTINCT b.time_bin) FROM selected_blocks s JOIN candidate_blocks b ON b.id=s.block WHERE b.split=?',(split,)).fetchone()[0]
                    self.assertGreaterEqual(bins,3)
                    for target,blob in rows:
                        ids=np.frombuffer(blob,dtype='<i8')
                        self.assertEqual(int(ids[-1]),target)
                        np.testing.assert_array_equal(np.diff(ids),np.ones(3,dtype=int))
                    result.extend(target for target,_ in rows)
                return result
        self.assertEqual(selection(),selection(invert_labels=True))
        self.assertEqual(allocate({'a':1,'b':99},10,42,'test'),{'a':1,'b':9})

    def test_explicit_time_policy(self):
        morning = timestamp('7/7/2017 8:59', 'cicids2017')[0]
        afternoon = timestamp('7/7/2017 1:00', 'cicids2017')[0]
        self.assertEqual(afternoon-morning, (4*3600+60)*1_000_000)
        self.assertEqual(timestamp('7/7/2017 8:59', 'cicids2017')[1], 60_000_000)
        with self.assertRaises(ValueError):
            timestamp('7/7/2017 6:00', 'cicids2017')

    def test_end_to_end_alignment_and_train_fit(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root/'flows.csv'
            with path.open('w',encoding='utf-8',newline='') as f:
                writer=csv.writer(f)
                writer.writerow(['Source IP','Destination IP','Timestamp','Flow Duration','Protocol','Source Port','Packets','Label'])
                for i in range(400):
                    dt=datetime(2018,12,1,9)+timedelta(seconds=i*10)
                    predictor_i=0 if i==399 else i
                    duration=-1 if i==10 else 100+predictor_i
                    writer.writerow(['192.0.2.1','192.0.2.2',dt.strftime('%Y-%m-%d %H:%M:%S'),duration,6,1000+predictor_i,predictor_i,'BENIGN'])
                writer.writerow(['']*8)
            args=parse_args(['--dataset','cicddos2019','--mode','flow-sequence',
                             '--input',str(path),'--output-dir',str(root/'output'),
                             '--all-rows','--sequence-length','4','--total-samples','120',
                             '--session-gap-seconds','20','--horizon-seconds','40',
                             '--allow-missing-classes','--chunk','17'])
            output=run(args,get_dataset(args.dataset))
            self.assertTrue((output/'PILOT_COMPLETED').exists())
            with self.assertRaises(ValueError):
                next(iter_window_batches(output,'train'))
            with closing(sqlite3.connect(output/'windows_manifest.sqlite')) as db:
                self.assertEqual(db.execute('SELECT count(*) FROM flows WHERE record IN (0,399) AND split IS NULL').fetchone()[0],2)
                self.assertEqual(db.execute('SELECT count(*) FROM flows WHERE record=10').fetchone()[0],0)
                for split in ('train','validation','test'):
                    sequence=list(iter_window_batches(output,split,batch_size=7,allow_pilot=True))
                    flow=list(iter_window_batches(output,split,representation='flow',batch_size=7,allow_pilot=True))
                    history=list(iter_window_batches(output,split,representation='history',batch_size=7,allow_pilot=True))
                    self.assertTrue(sequence)
                    for (sx,sy,si),(fx,fy,fi),(hx,hy,hi) in zip(sequence,flow,history):
                        np.testing.assert_array_equal(sx[:,:,-1],fx)
                        np.testing.assert_array_equal(sy,fy)
                        np.testing.assert_array_equal(sy,hy)
                        self.assertEqual(si,fi); self.assertEqual(si,hi)
                        self.assertTrue(np.isfinite(hx).all())
                    for blob, in db.execute('SELECT history FROM windows WHERE split=?',(split,)):
                        for fid in np.frombuffer(blob,dtype='<i8'):
                            self.assertEqual(db.execute('SELECT split FROM selected WHERE flow=?',(int(fid),)).fetchone()[0],split)
                import pickle
                with (output/'preprocessor.pkl').open('rb') as f:
                    processor=pickle.load(f)
                self.assertEqual(processor.scaler.n_samples_seen_,db.execute("SELECT count(*) FROM selected WHERE split='train'").fetchone()[0])


if __name__=='__main__':
    unittest.main()
