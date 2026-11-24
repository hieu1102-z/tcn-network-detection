"""Offline approximate-time flow windows. Disk-backed index, bounded CSV reads.

Block holdout within each source file is a within-capture evaluation, not
generalization to unseen capture days. No labels determine sessions or ordering.
"""
from collections import Counter, OrderedDict
from dataclasses import replace
from datetime import datetime, timedelta
import csv
import hashlib
import ipaddress
import json
from pathlib import Path
import pickle
import sqlite3
import uuid

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .common import SPLITS, normalize_header, source_hash, write_json
from .pipeline import Preprocessor, check_space, clean, vector_bytes
from .window_selection import POLICY, select_windows, coverage_reports


def timestamp(raw, dataset):
    """Capture-local naive microseconds; explicit daytime rule for these CSVs."""
    text = str(raw).strip()
    if dataset == 'cicids2017':
        formats = ('%d/%m/%Y %H:%M', '%d/%m/%Y %H:%M:%S')
    else:
        formats = ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d %H:%M:%S')
    dt = None
    for fmt in formats:
        try:
            dt = datetime.strptime(text, fmt)
            break
        except ValueError:
            pass
    if dt is None:
        raise ValueError('timestamp_parse_failure')
    if dataset == 'cicids2017':
        if not datetime(2017, 7, 3).date() <= dt.date() <= datetime(2017, 7, 7).date():
            raise ValueError('unexpected_capture_date')
        if 1 <= dt.hour <= 5:
            dt += timedelta(hours=12)
        elif not 8 <= dt.hour <= 12:
            raise ValueError('ambiguous_capture_hour')
    elif dt.date() != datetime(2018, 12, 1).date():
        raise ValueError('unexpected_capture_date')
    delta = dt - datetime(1970, 1, 1)
    us = (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds
    resolution = 60_000_000 if text.count(':') == 1 else 1 if '.' in text else 1_000_000
    return us, resolution, dt.date().isoformat()


def frames(path, spec, args):
    offset = 0
    with pd.read_csv(path, encoding=spec.encoding, dtype='string', keep_default_na=False,
                     skip_blank_lines=False, chunksize=args.chunksize,
                     nrows=None if args.all_rows else args.nrows) as reader:
        for frame in reader:
            frame.columns = normalize_header(frame.columns)
            frame = frame.reset_index(drop=True)
            indices = np.arange(offset, offset + len(frame))
            offset += len(frame)
            empty = frame.fillna('').apply(lambda col: col.str.strip().eq('')).all(axis=1)
            yield frame.loc[~empty].reset_index(drop=True), indices[~empty], int(empty.sum())


def fit_processor(numeric, protocols, columns):
    valid = np.flatnonzero(np.isfinite(numeric).any(axis=0)).tolist()
    imputer = SimpleImputer(strategy='median') if valid else None
    encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
    pieces = [imputer.fit_transform(numeric[:, valid])] if valid else []
    names = [columns[i] for i in valid]
    pieces.append(encoder.fit_transform(np.asarray(protocols, dtype=object).reshape(-1, 1)))
    names.extend(encoder.get_feature_names_out(['Protocol']).tolist())
    base = np.concatenate(pieces, axis=1)
    keep = np.flatnonzero(np.ptp(base, axis=0) > 0).tolist()
    if not keep:
        raise ValueError('No nonconstant training features')
    processor = Preprocessor(columns, valid, imputer, encoder, keep, [names[i] for i in keep])
    processor.scaler = StandardScaler().fit(processor.transform(numeric, protocols))
    return processor


def run(args, spec):
    # Time rules are frozen in run_config before examining model scores.
    spec = replace(spec, encoding='cp1252' if spec.name == 'cicids2017' else 'utf-8-sig')
    files = [args.input] if args.input else sorted((args.data_dir or Path('data/raw') / spec.name).glob('*.csv'))
    if not files:
        raise FileNotFoundError('No raw CSV files')
    output = args.output_dir / spec.name / 'flow_sequence' / (datetime.now().strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex[:8])
    output.mkdir(parents=True, exist_ok=False)
    reserve = lambda: check_space(output, args.min_free_gib)
    reserve()
    config = {**vars(args), 'method': 'within-source-time-block-holdout',
              'ordering': 'estimated_end_time_then_source_hash_record_index',
              'ordering_quality': 'approximate', 'clock': 'capture-local-naive',
              'time_rule': 'CICIDS daytime 1..5 -> 13..17; 8..12 unchanged; other hours rejected',
              'gap_horizon_policy': 'explicit fixed configuration; not optimized using heldout data',
              'duplicate_policy': 'quarantine all raw predictor fingerprints spanning splits',
              'selection_policy': POLICY,
              'scope': 'full_selected_files' if args.all_rows else 'pilot_file_heads'}
    write_json(output / 'run_config.json', config)
    db = sqlite3.connect(output / 'windows_manifest.sqlite')
    try:
        db.executescript('''PRAGMA cache_size=-32768; PRAGMA temp_store=FILE;
            CREATE TABLE sources(id INTEGER PRIMARY KEY,path TEXT,hash TEXT UNIQUE);
            CREATE TABLE flows(id INTEGER PRIMARY KEY,source INTEGER,record INTEGER,
              capture TEXT,host TEXT,start INTEGER,end INTEGER,resolution INTEGER,y INTEGER,
              fingerprint BLOB,split TEXT, UNIQUE(source,record));
            CREATE TABLE windows(id INTEGER PRIMARY KEY,split TEXT,y INTEGER,target INTEGER,
              span INTEGER,history BLOB);
            CREATE TABLE selected(flow INTEGER PRIMARY KEY,split TEXT,shard INTEGER,local_row INTEGER);
        ''')
        manifest, quality = [], Counter()
        label_ids = {label: i for i, label in enumerate(spec.labels)}
        columns = None
        for sid, path in enumerate(files, 1):
            print(f'Indexing {path.name}', flush=True)
            digest = source_hash(path)
            db.execute('INSERT INTO sources VALUES (?,?,?)', (sid, str(path.resolve()), digest))
            header = normalize_header(pd.read_csv(path, encoding=spec.encoding, nrows=0).columns)
            required = {'Source IP', 'Destination IP', 'Timestamp', 'Flow Duration', 'Protocol', 'Label'}
            if not required <= set(header):
                raise ValueError(f'{path}: missing {required - set(header)}')
            excluded = {x.casefold() for x in (*spec.metadata_columns, *spec.excluded_columns, 'Label', 'Protocol')}
            current = sorted(x for x in header if x.casefold() not in excluded and not x.casefold().startswith('unnamed:'))
            if columns is not None and columns != current:
                raise ValueError('Predictor schemas differ across source files')
            columns = current
            source_counts = Counter()
            for frame, indices, empty in frames(path, spec, args):
                reserve()
                source_counts['empty'] += empty
                if frame.empty:
                    continue
                numeric, protocols, labels, reasons = clean(frame, columns, 'Protocol', spec)
                rows = []
                for i, record in enumerate(indices):
                    source_counts['nonempty'] += 1
                    if reasons[i]:
                        source_counts[reasons[i]] += 1
                        continue
                    try:
                        start, resolution, capture = timestamp(frame.at[i, 'Timestamp'], spec.name)
                        duration = float(frame.at[i, 'Flow Duration'])
                        if not np.isfinite(duration) or duration < 0 or duration != int(duration):
                            raise ValueError('invalid_duration_metadata')
                        host = str(ipaddress.ip_address(frame.at[i, 'Destination IP'].strip()))
                        ipaddress.ip_address(frame.at[i, 'Source IP'].strip())
                        end = start + int(duration)
                    except ValueError as exc:
                        source_counts['metadata_invalid:' + str(exc)] += 1
                        continue
                    payload = vector_bytes(numeric[i]) + protocols[i].encode()
                    rows.append((sid, int(record), capture, host, start, end, resolution,
                                 label_ids[labels[i]], hashlib.sha256(payload).digest()))
                db.executemany('INSERT INTO flows(source,record,capture,host,start,end,resolution,y,fingerprint) VALUES (?,?,?,?,?,?,?,?,?)', rows)
                source_counts['kept'] += len(rows)
                db.commit()
            manifest.append(dict(source_id=sid, file=str(path.resolve()), sha256=digest,
                                 encoding=spec.encoding, counts=dict(source_counts)))
            quality.update(source_counts)
        write_json(output / 'source_manifest.json', manifest)
        # Split each source's time axis, purge intersecting intervals with an
        # embargo H plus timestamp precision margin on both sides of each cut.
        cuts = []
        for sid, low, high, resolution in db.execute('SELECT source,min(end),max(end),max(resolution) FROM flows GROUP BY source').fetchall():
            first = low + int((high - low) * args.ratios[0])
            second = low + int((high - low) * sum(args.ratios[:2]))
            margin = int(args.horizon_seconds * 1e6) + resolution
            db.execute("UPDATE flows SET split=CASE WHEN end < ? THEN 'train' WHEN start > ? AND end < ? THEN 'validation' WHEN start > ? THEN 'test' END WHERE source=?",
                       (first-margin, first+margin, second-margin, second+margin, sid))
            cuts.append(dict(source_id=sid, cut1=first, cut2=second, embargo_us=margin))
        reserve()
        db.execute('CREATE INDEX fingerprints ON flows(fingerprint,split)')
        db.execute('''UPDATE flows SET split=NULL WHERE fingerprint IN
            (SELECT fingerprint FROM flows WHERE split IS NOT NULL GROUP BY fingerprint HAVING count(DISTINCT split)>1)''')
        db.execute('DROP INDEX fingerprints')
        db.execute('CREATE INDEX flow_order ON flows(source,split,capture,host,end,record)')
        db.commit()
        budgets = [int(args.total_samples * r) for r in args.ratios]
        budgets[-1] = args.total_samples - sum(budgets[:-1])
        print('Building eligible blocks and distributing source/host/time quotas...',flush=True)
        eligible, excluded = select_windows(db,args,budgets,reserve)
        write_json(output / 'protocol_config.json', {**config, 'cuts': cuts, 'requested_split_samples': dict(zip(SPLITS, budgets)),
                   'file_budget_policy': POLICY})
        support = coverage_reports(db,output,label_ids,eligible,excluded)
        missing = {split: [label for label, y in label_ids.items() if not support.get((split, y))] for split in SPLITS}
        with (output / 'split_support.csv').open('w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f); writer.writerow(['split','label','target_windows'])
            writer.writerows((split,label,support.get((split,y),0)) for split in SPLITS for label,y in label_ids.items())
        report = {'quality': dict(quality), 'missing_classes': missing,
                  'actual_samples': {s: sum(n for (sp,y),n in support.items() if sp==s) for s in SPLITS},
                  'split_unassigned_or_purged': db.execute('SELECT count(*) FROM flows WHERE split IS NULL').fetchone()[0],
                  'limitations': ['Approximate time ordering; within-source blocks, not unseen-day generalization',
                                 'Equal-capacity source/host/time quotas change population distribution; no class coverage guarantee',
                                 'Pilot file heads cannot establish full-dataset class coverage']}
        write_json(output / 'preprocessing_report.json', report)
        if any(missing.values()) and not args.allow_missing_classes:
            raise ValueError('Missing target classes after block split/windowing. Inspect split_support.csv; no COMPLETED marker. --allow-missing-classes is for pilot only.')
        if any(not report['actual_samples'][s] for s in SPLITS):
            raise ValueError('At least one split has no windows')
        count = db.execute("SELECT count(*) FROM selected WHERE split='train'").fetchone()[0]
        if count * (len(columns)+260) * 8 * 6 > args.max_fit_gib * 1024**3:
            raise MemoryError('Estimated training fit exceeds --max-fit-gib')
        # Second CSV pass materializes only union(target + history) of selected
        # windows on disk, never all 50M feature rows in RAM.
        size = db.execute('SELECT count(*) FROM selected').fetchone()[0]
        matrix_path = output / 'work_numeric.npy'
        numeric = np.lib.format.open_memmap(matrix_path, mode='w+', dtype='float32', shape=(size,len(columns)))
        protocols, metadata, offset = [], [], 0
        db.execute('CREATE INDEX selected_by_split ON selected(split)')
        for sid, path in enumerate(files, 1):
            wanted = dict(db.execute('SELECT f.record,f.id FROM flows f JOIN selected s ON s.flow=f.id WHERE f.source=?', (sid,)))
            for frame, indices, _ in frames(path, spec, args):
                reserve()
                positions = [i for i,r in enumerate(indices) if int(r) in wanted]
                if not positions:
                    continue
                sub = frame.iloc[positions].reset_index(drop=True)
                values, tokens, _, reasons = clean(sub, columns, 'Protocol', spec)
                if any(reasons):
                    raise ValueError('Cleaning differs between passes')
                numeric[offset:offset+len(sub)] = values
                for j,i in enumerate(positions):
                    fid = wanted[int(indices[i])]
                    protocols.append(tokens[j])
                    metadata.append((fid, sid, int(indices[i]), sub.at[j,'Timestamp'], sub.at[j,'Label']))
                    db.execute('UPDATE selected SET local_row=? WHERE flow=?', (offset+j, fid))
                offset += len(sub)
            if source_hash(path) != manifest[sid-1]['sha256']:
                raise ValueError('Source changed during preprocessing')
        if offset != size:
            raise ValueError('Selected feature count mismatch')
        train_offsets = np.asarray([r[0] for r in db.execute("SELECT local_row FROM selected WHERE split='train' ORDER BY local_row")], dtype=int)
        processor = fit_processor(numeric[train_offsets], [protocols[i] for i in train_offsets], columns)
        with (output / 'preprocessor.pkl').open('wb') as f:
            pickle.dump(processor, f)
        write_json(output / 'feature_schema.json', {'features':processor.feature_columns, 'numeric_columns':columns,
                   'dtype':'float32', 'stored':'imputed_encoded_unscaled', 'fit_rows':len(train_offsets),
                   'fit_scope':'union of selected train targets and history only'})
        write_json(output / 'label_mapping.json', {'label_to_id':label_ids, 'raw_to_canonical':spec.label_mapping})
        (output / 'flow_shards').mkdir()
        shard_rows = []
        for split in SPLITS:
            offsets = [r[0] for r in db.execute('SELECT local_row FROM selected WHERE split=? ORDER BY local_row',(split,))]
            for begin in range(0,len(offsets),args.chunksize):
                reserve()
                ix = offsets[begin:begin+args.chunksize]
                shard = len(shard_rows)
                feature_path = f'flow_shards/features_{shard:06d}.npy'
                meta_path = f'flow_shards/metadata_{shard:06d}.csv'
                np.save(output / feature_path, processor.transform(numeric[ix], [protocols[i] for i in ix]), allow_pickle=False)
                with (output / meta_path).open('w',encoding='utf-8',newline='') as f:
                    writer=csv.writer(f)
                    writer.writerow(['flow_id','row_id','source_id','record_index','timestamp_raw','label_raw','capture_id','destination_host','start_us','end_estimate_us','resolution_us','label_id','split'])
                    for local,i in enumerate(ix):
                        fid,sid,record,raw,label = metadata[i]
                        extra=db.execute('SELECT capture,host,start,end,resolution,y FROM flows WHERE id=?',(fid,)).fetchone()
                        writer.writerow([fid,f"{manifest[sid-1]['sha256']}:{record}",sid,record,raw,label,*extra,split])
                        db.execute('UPDATE selected SET shard=?,local_row=? WHERE flow=?',(shard,local,fid))
                shard_rows.append([shard,split,feature_path,meta_path,len(ix),source_hash(output / feature_path),source_hash(output / meta_path)])
        with (output / 'shards.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f); writer.writerow(['shard_id','split','features','metadata','rows','features_sha256','metadata_sha256']); writer.writerows(shard_rows)
        db.commit()
        if db.execute('SELECT count(*) FROM selected WHERE shard IS NULL').fetchone()[0]:
            raise ValueError('Unexported selected flows')
        numeric.flush(); del numeric
        matrix_path.unlink()
        # Common targets are independent of loader representation.
        with (output / 'common_targets.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f); writer.writerow(['window_id','split','label_id','target_row_id'])
            for wid,split,y,sha,record in db.execute('SELECT w.id,w.split,w.y,s.hash,f.record FROM windows w JOIN flows f ON f.id=w.target JOIN sources s ON s.id=f.source ORDER BY w.id'):
                writer.writerow([wid,split,y,f'{sha}:{record}'])
        marker = 'PILOT_COMPLETED' if args.allow_missing_classes or not args.all_rows else 'COMPLETED'
        (output / marker).write_text('Inspect protocol and split_support before training.\n',encoding='utf-8')
        print(f'Saved flow sequence run: {output}',flush=True)
        return output
    except Exception as exc:
        write_json(output / 'FAILED.json', {'error':str(exc), 'type':type(exc).__name__})
        raise
    finally:
        db.close()


def iter_window_batches(run_dir, split, representation='sequence', batch_size=128, scaled=False, allow_pilot=False):
    """Yield X,y,window IDs. Sequence [B,F,L]; history last/mean/std/min/max/span seconds."""
    run_dir=Path(run_dir)
    if split not in SPLITS or representation not in ('sequence','flow','history') or batch_size <= 0:
        raise ValueError('Invalid loader arguments')
    if not (run_dir/'COMPLETED').exists() and not (allow_pilot and (run_dir/'PILOT_COMPLETED').exists()):
        raise ValueError('Run is incomplete or pilot access was not explicitly enabled')
    if scaled and representation=='history':
        raise ValueError('History requires a separate scaler fitted on train target vectors')
    with (run_dir/'preprocessor.pkl').open('rb') as f:
        processor=pickle.load(f)
    with (run_dir/'shards.csv').open(encoding='utf-8',newline='') as f:
        shards={int(r['shard_id']):r['features'] for r in csv.DictReader(f)}
    db=sqlite3.connect(run_dir/'windows_manifest.sqlite')
    cache=OrderedDict()
    try:
        cursor=db.execute('SELECT id,y,span,history FROM windows WHERE split=? ORDER BY id',(split,))
        while rows:=cursor.fetchmany(batch_size):
            tensors=[]
            for wid,y,span,blob in rows:
                values=[]
                for fid in np.frombuffer(blob,dtype='<i8'):
                    match=db.execute('SELECT shard,local_row,split FROM selected WHERE flow=?',(int(fid),)).fetchone()
                    if match is None or match[2]!=split:
                        raise ValueError('Window flow missing or crossing split')
                    shard=match[0]
                    if shard not in cache:
                        if len(cache)>=8:
                            _,old=cache.popitem(last=False)
                            old._mmap.close()
                        cache[shard]=np.load(run_dir/shards[shard],mmap_mode='r',allow_pickle=False)
                    cache.move_to_end(shard)
                    values.append(np.array(cache[shard][match[1]],copy=True))
                matrix=np.stack(values)
                if scaled:
                    matrix=processor.scaled(matrix)
                if representation=='sequence':
                    vector=matrix.T
                elif representation=='flow':
                    vector=matrix[-1]
                else:
                    vector=np.concatenate([matrix[-1],matrix.mean(0),matrix.std(0,ddof=0),matrix.min(0),matrix.max(0),[span/1e6]])
                tensors.append(vector)
            yield np.asarray(tensors,dtype=np.float32),np.asarray([r[1] for r in rows],dtype=np.int64),[r[0] for r in rows]
    finally:
        for array in cache.values():
            array._mmap.close()
        db.close()
