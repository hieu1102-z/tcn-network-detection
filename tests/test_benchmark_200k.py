import csv
from contextlib import closing
from datetime import datetime, timedelta
import json
from pathlib import Path
import pickle
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from src.preprocess import parse_args
from src.preprocessing import get_dataset
from src.preprocessing.benchmark_200k import run, iter_benchmark_batches, contract, component_split, times
from src.preprocessing.common import source_hash


class Benchmark200kTests(unittest.TestCase):
    def fixture(self, root, dataset='cicddos2019'):
        spec=get_dataset(dataset)
        path=root/'flows.csv'
        with path.open('w',encoding='cp1252' if dataset=='cicids2017' else 'utf-8',newline='') as f:
            w=csv.writer(f)
            w.writerow(['Source IP','Destination IP','Timestamp','Flow Duration','Protocol','Source Port','Signal','Rate','Label'])
            for i in range(160*len(spec.labels)):
                y=i//160
                dt=datetime(2017,7,7,9) if dataset=='cicids2017' else datetime(2018,12,1,9)
                dt+=timedelta(seconds=i%160)
                label=spec.labels[y].replace(' - ',' – ')
                w.writerow(['192.0.2.1' if i!=10 else 'bad-ip',f'198.51.100.{y+1}',
                            dt.strftime('%d/%m/%Y %H:%M:%S' if dataset=='cicids2017' else '%Y-%m-%d %H:%M:%S'),
                            -1 if i==7 else 0,999 if i==11 else 6,1.5 if i==12 else 1000,
                            '' if i==9 else i,'inf' if i==8 else i+1,label])
            # Same raw predictors, different host/time and label: must stay one component.
            w.writerow(['192.0.2.2','203.0.113.1','07/07/2017 10:00:00' if dataset=='cicids2017' else '2018-12-01 10:00:00',0,6,1000,0,1,spec.labels[1]])
            w.writerow(['']*9)
        cfg={'dataset':dataset,'numeric_features':['Flow Duration','Source Port','Signal','Rate'],
             'sequence_length':4,'block_size':8,'session_gap_seconds':2,'horizon_seconds':10,'shard_rows':17,
             'time_rule':'cicids-daytime-v1' if dataset=='cicids2017' else 'cicddos-local-20181201-v1',
             'time_validation':{'status':'provisional','evidence':[]},'feature_validation':{'status':'provisional','evidence':[]}}
        config=root/'config.json';config.write_text(json.dumps(cfg),encoding='utf-8')
        args=parse_args(['--dataset',dataset,'--mode','benchmark-200k','--config',str(config),
                         '--input',str(path),'--output-dir',str(root/'output'),'--all-rows','--pilot',
                         '--total-samples','1400','--chunk','31','--max-fit-gib','2'])
        return args,spec,path,config

    def check_run(self, dataset, exclude_rare=False):
        with tempfile.TemporaryDirectory() as folder:
            args,spec,path,config=self.fixture(Path(folder),dataset)
            final_fixture=dataset=='cicddos2019' or exclude_rare
            args.keep_scratch=not final_fixture
            if final_fixture:
                # Offline final with provisional extractor evidence, not Linux parity.
                cfg=json.loads(config.read_text())
                cfg['time_validation']={'status':'verified','evidence':[str(config)]}
                cfg['feature_validation']={'status':'provisional','evidence':[str(config)]}
                if exclude_rare:
                    cfg['excluded_labels']={name:'Synthetic scope decision' for name in
                        ('Heartbleed','Infiltration','Web Attack - Sql Injection')}
                config.write_text(json.dumps(cfg));args.pilot=False
            before=source_hash(path)
            output=run(args,spec)
            self.assertEqual(before,source_hash(path))
            self.assertTrue((output/('OFFLINE_COMPLETED' if final_fixture else 'PILOT_COMPLETED')).exists())
            readiness=json.loads((output/'reports/readiness.json').read_text())
            self.assertEqual(readiness['offline_training_ready'],final_fixture)
            self.assertFalse(readiness['deployment_ready'])
            self.assertFalse((output/'COMPLETED').exists())
            if not final_fixture:
                with self.assertRaises(ValueError):next(iter_benchmark_batches(output,'train'))
            else:
                self.assertTrue(next(iter_benchmark_batches(output,'train'))[3])
            if exclude_rare:
                mapping=json.loads((output/'label_mapping.json').read_text())
                self.assertEqual(len(mapping['label_to_id']),12)
                self.assertEqual(sorted(mapping['label_to_id'].values()),list(range(12)))
                self.assertFalse(set(mapping['excluded_labels']) & set(mapping['raw_to_canonical'].values()))
                with (output/'reports/excluded_labels.csv').open(encoding='utf-8') as f:
                    exclusions=list(csv.DictReader(f))
                self.assertEqual(sum(int(r['count']) for r in exclusions),480)
                cleaning=json.loads((output/'reports/row_cleaning.json').read_text())
                self.assertEqual(cleaning['excluded_by_scope'],480)
                with (output/'reports/sampling_summary.csv').open(encoding='utf-8') as f:
                    self.assertEqual({r['label'] for r in csv.DictReader(f)},set(mapping['label_to_id']))
            with closing(sqlite3.connect(output/'manifest.sqlite')) as db:
                count=db.execute('SELECT count(*) FROM selected').fetchone()[0]
                self.assertEqual(count,db.execute('SELECT count(*) FROM flows').fetchone()[0])
                self.assertLess(count,160*len(spec.labels))
                self.assertEqual(db.execute('SELECT count(*) FROM blocks WHERE chosen!=1').fetchone()[0],0)
                self.assertEqual(db.execute('SELECT count(DISTINCT host_id) FROM flows').fetchone()[0],
                                 db.execute('SELECT count(*) FROM hosts').fetchone()[0])
                self.assertEqual(count,db.execute('SELECT count(*) FROM windows').fetchone()[0])
                self.assertLessEqual(abs(count-1400),8)
                self.assertEqual(db.execute('SELECT count(*) FROM flows WHERE record IN (7,10,11)').fetchone()[0],0)
                # Cell parse/port/rate errors retain eligible rows for train-only imputation.
                self.assertEqual(db.execute('SELECT count(*) FROM flows WHERE record IN (8,9,12)').fetchone()[0],3)
                self.assertIsNone(db.execute('SELECT 1 FROM flows WHERE split IS NOT NULL GROUP BY fingerprint HAVING count(DISTINCT split)>1').fetchone())
                with (output/'preprocessor.pkl').open('rb') as f:processor=pickle.load(f)
                self.assertEqual(processor.scaler.n_samples_seen_,db.execute("SELECT count(*) FROM selected WHERE split='train'").fetchone()[0])
                for s in ('train','validation','test'):
                    seq=list(iter_benchmark_batches(output,s,batch_size=23,scaled=True,allow_pilot=True))
                    flow=list(iter_benchmark_batches(output,s,'flow',batch_size=23,scaled=True,allow_pilot=True))
                    hist=list(iter_benchmark_batches(output,s,'history',batch_size=23,allow_pilot=True))
                    self.assertTrue(seq)
                    for (x,m,y,ids),(f,fm,fy,fi),(h,hm,hy,hi) in zip(seq,flow,hist):
                        np.testing.assert_array_equal(x[:,:,-1],f)
                        np.testing.assert_array_equal(y,fy);np.testing.assert_array_equal(y,hy)
                        np.testing.assert_array_equal(m,fm);np.testing.assert_array_equal(m,hm)
                        self.assertEqual(ids,fi);self.assertEqual(ids,hi)
                        self.assertEqual(h.shape[1],5*x.shape[1]+2)
                        np.testing.assert_array_equal(h[:,-1],m.sum(1))
                        self.assertTrue(np.isfinite(x).all());self.assertTrue(np.isfinite(h).all())
                        for row,mask in zip(x,m):self.assertTrue((row[:,~mask]==0).all())
                    # Every split retains warm-up singleton targets.
                    self.assertTrue(any((m.sum(1)==1).any() for _,m,_,_ in seq))
                    # Independently recompute first history vector from stored real tokens.
                    _,span,blob=db.execute('SELECT id,span,history FROM windows WHERE split=? ORDER BY id LIMIT 1',(s,)).fetchone()
                    with (output/'shards.csv').open(encoding='utf-8') as f:
                        shards={int(r['shard_id']):r['features'] for r in csv.DictReader(f)}
                    vectors=[]
                    for fid in np.frombuffer(blob,dtype='<i8'):
                        shard,local=db.execute('SELECT shard,local_row FROM selected WHERE flow=?',(int(fid),)).fetchone()
                        vectors.append(np.load(output/shards[shard],allow_pickle=False)[local])
                    v=np.asarray(vectors,dtype=np.float64)
                    expected=np.concatenate([v[-1],v.mean(0),v.std(0),v.min(0),v.max(0),[span/1e6,len(v)]])
                    np.testing.assert_allclose(hist[0][0][0],expected,rtol=1e-6,atol=1e-5)
                # Independently verify imputer statistics use only selected train raw rows.
                signal=processor.numeric_columns.index('Signal')
                train_records=[r[0] for r in db.execute("SELECT f.record FROM selected s JOIN flows f ON f.id=s.flow WHERE s.split='train'")]
                raw=[0 if r==160*len(spec.labels) else r for r in train_records if r!=9]
                valid_index=processor.numeric_indices.index(signal)
                self.assertEqual(processor.imputer.statistics_[valid_index],np.median(raw))
            gate=json.loads((output/'reports/leakage_checks.json').read_text())
            self.assertTrue(gate['one_target_per_stored_flow'])
            storage=json.loads((output/'reports/storage_report.json').read_text())
            self.assertEqual(storage['fingerprint_rows_computed'],count)
            self.assertGreater(storage['raw_index_rows'],count)
            if args.keep_scratch:
                self.assertFalse(storage['scratch_removed'])
                with closing(sqlite3.connect(Path(storage['scratch_directory'])/'index.sqlite')) as raw_db:
                    self.assertEqual(raw_db.execute('SELECT count(*) FROM flows').fetchone()[0],storage['raw_index_rows'])
                    raw_columns={r[1] for r in raw_db.execute('PRAGMA table_info(flows)')}
                    self.assertNotIn('fingerprint',raw_columns)
                    self.assertNotIn('src',raw_columns)
            else:
                self.assertTrue(storage['scratch_removed'])
                self.assertFalse(Path(storage['scratch_directory']).exists())
            return

    def test_ddos_end_to_end(self):self.check_run('cicddos2019')
    def test_ids_end_to_end(self):self.check_run('cicids2017')
    def test_ids_twelve_class_scope_end_to_end(self):self.check_run('cicids2017',exclude_rare=True)

    def test_invalid_excluded_labels_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            args,spec,_,config=self.fixture(Path(folder))
            cfg=json.loads(config.read_text())
            for excluded in (['WebDDoS'], {'BENIGN':'rare'}, {'unknown':'rare'}, {'WebDDoS':''}):
                cfg['excluded_labels']=excluded
                config.write_text(json.dumps(cfg))
                with self.assertRaisesRegex(ValueError,'excluded_labels'):contract(args,spec)

    def test_final_requires_evidence_and_coverage(self):
        with tempfile.TemporaryDirectory() as folder:
            args,spec,_,config=self.fixture(Path(folder))
            args.pilot=False
            with self.assertRaisesRegex(ValueError,'verified'):contract(args,spec)
            cfg=json.loads(config.read_text())
            cfg['feature_validation']={'status':'verified','evidence':['missing-proof-file']}
            cfg['time_validation']={'status':'verified','evidence':[str(config)]}
            config.write_text(json.dumps(cfg))
            with self.assertRaisesRegex(ValueError,'Missing validation evidence'):contract(args,spec)

    def test_final_missing_support_has_no_completion_marker(self):
        with tempfile.TemporaryDirectory() as folder:
            args,spec,_,config=self.fixture(Path(folder))
            cfg=json.loads(config.read_text())
            # Synthetic fixture evidence only; not a claim about real CSV/Linux parity.
            evidence={'status':'verified','evidence':[str(config)]}
            cfg['time_validation']=cfg['feature_validation']=evidence
            config.write_text(json.dumps(cfg))
            args.pilot=False;args.total_samples=50
            with self.assertRaises(ValueError):run(args,spec)
            outputs=list((Path(folder)/'output'/spec.name/'benchmark_200k').iterdir())
            self.assertEqual(len(outputs),1)
            self.assertTrue((outputs[0]/'FAILED.json').exists())
            self.assertFalse((outputs[0]/'COMPLETED').exists())
            self.assertFalse((outputs[0]/'OFFLINE_COMPLETED').exists())
            storage=json.loads((outputs[0]/'reports/storage_report.json').read_text())
            self.assertTrue(storage['scratch_removed'])

    def test_configuration_and_time_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            args,spec,_,config=self.fixture(Path(folder),'cicids2017')
            cfg=json.loads(config.read_text());cfg['numeric_features'].append('Label')
            config.write_text(json.dumps(cfg))
            with self.assertRaises(ValueError):contract(args,spec)
        import pandas as pd
        frame=pd.DataFrame({'Timestamp':['07/07/2017 1:00','07/07/2017 8:59','07/07/2017 6:00','bad']})
        start,_,_,bad=times(frame,get_dataset('cicids2017'))
        self.assertEqual(start[0]-start[1],(4*3600+60)*1000000)
        np.testing.assert_array_equal(bad,[False,False,True,True])

    def test_transitive_mixed_label_components(self):
        with closing(sqlite3.connect(':memory:')) as db:
            db.executescript('CREATE TABLE blocks(id INTEGER PRIMARY KEY,hist TEXT,chosen INTEGER,component INTEGER,split TEXT);'
                             'CREATE TABLE flows(id INTEGER PRIMARY KEY,block INTEGER,fingerprint BLOB,split TEXT,end INTEGER,source INTEGER,record INTEGER);')
            # A--B share fingerprint x, B--C share y: all three must remain together.
            for bid,h in [(1,{0:1}),(2,{1:2}),(3,{0:1}),(4,{0:1}),(5,{1:1}),(6,{0:1}),(7,{1:1})]:
                db.execute('INSERT INTO blocks VALUES (?,?,1,NULL,NULL)',(bid,json.dumps(h)))
            for bid,fp in [(1,b'x'),(2,b'x'),(2,b'y'),(3,b'y'),(4,b'a'),(5,b'b'),(6,b'c'),(7,b'd')]:
                db.execute('INSERT INTO flows(block,fingerprint,end,source,record) VALUES (?,?,0,1,0)',(bid,fp))
            component_split(db,[.7,.15,.15],42)
            rows=db.execute('SELECT DISTINCT component,split FROM blocks WHERE id IN (1,2,3)').fetchall()
            self.assertEqual(len(rows),1)
            self.assertIsNone(db.execute('SELECT 1 FROM flows GROUP BY fingerprint HAVING count(DISTINCT split)>1').fetchone())

    def test_estimate_only_does_not_read_raw_or_create_index(self):
        with tempfile.TemporaryDirectory() as folder:
            args,spec,_,_=self.fixture(Path(folder))
            args.estimate_only=True;args.pilot=False
            with patch('src.preprocessing.benchmark_200k.source_hash',side_effect=AssertionError('must not hash raw')):
                output=run(args,spec)
            self.assertTrue((output/'ESTIMATE_ONLY').exists())
            self.assertFalse((output/'manifest.sqlite').exists())
            self.assertFalse((args.output_dir/'.scratch').exists())
            preflight=json.loads((output/'reports/disk_preflight.json').read_text())
            self.assertGreater(preflight['estimated_rows'],0)
            self.assertEqual({r['mean_flows_per_block'] for r in preflight['scenarios']},{1,8})

    def test_low_disk_stops_before_raw_hash(self):
        import shutil
        with tempfile.TemporaryDirectory() as folder:
            args,spec,_,_=self.fixture(Path(folder))
            usage=shutil.disk_usage(folder)
            empty=type(usage)(usage.total,usage.total,0)
            with patch('src.preprocessing.compact_index.shutil.disk_usage',return_value=empty), \
                 patch('src.preprocessing.benchmark_200k.source_hash',side_effect=AssertionError('must not hash raw')):
                with self.assertRaisesRegex(OSError,'Disk preflight failed'):run(args,spec)
            output=next((args.output_dir/spec.name/'benchmark_200k').iterdir())
            self.assertFalse((output/'manifest.sqlite').exists())
            self.assertTrue((output/'FAILED.json').exists())

    def test_offline_provisional_features_require_evidence_and_explicit_time(self):
        with tempfile.TemporaryDirectory() as folder:
            args,spec,_,config=self.fixture(Path(folder))
            args.pilot=False
            cfg=json.loads(config.read_text())
            cfg['time_validation']={'status':'accepted_approximate','evidence':[str(config)]}
            cfg['time_semantics']={'ordering':'approximate','timezone':'capture-local-naive','exact_packet_order':False}
            config.write_text(json.dumps(cfg))
            with self.assertRaisesRegex(ValueError,'feature_validation'):contract(args,spec)
            cfg['feature_validation']={'status':'provisional','evidence':[str(config)]}
            config.write_text(json.dumps(cfg))
            self.assertEqual(contract(args,spec)['time_validation']['status'],'accepted_approximate')
            cfg['time_semantics']['exact_packet_order']=True
            config.write_text(json.dumps(cfg))
            with self.assertRaisesRegex(ValueError,'time_validation'):contract(args,spec)

    def test_compact_scratch_has_no_fingerprint_or_ip_text_per_flow(self):
        from src.preprocessing.compact_index import SCRATCH_SCHEMA, Interner
        with closing(sqlite3.connect(':memory:')) as db:
            db.executescript(SCRATCH_SCHEMA)
            names={r[1] for r in db.execute('PRAGMA table_info(flows)')}
            self.assertEqual(names,{'id','source','record','capture','host','end','y'})
            hosts=Interner(db,'hosts','ip',capacity=1)
            first=hosts.get('192.0.2.1')
            hosts.get('192.0.2.2')
            self.assertEqual(first,hosts.get('192.0.2.1'))


if __name__=='__main__':unittest.main()
