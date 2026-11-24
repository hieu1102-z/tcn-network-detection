"""Whole contiguous blocks -> predictor components -> one target per stored flow.

No learned transform or model score participates in sampling. The full raw index
stores integer metadata only; fingerprints/features are computed for selected rows.
"""
from collections import Counter, deque
from dataclasses import replace
from datetime import datetime
from functools import lru_cache
import csv
import hashlib
import ipaddress
import json
import math
from pathlib import Path
import pickle
import sqlite3
import tempfile
import uuid

import numpy as np
import pandas as pd

from .common import SPLITS, normalize_header, source_hash, write_json
from .flow_sequence import frames, fit_processor
from .pipeline import MISSING, check_space, vector_bytes
from .compact_index import (FINAL_SCHEMA, SCRATCH_SCHEMA, Interner, build_blocks,
                            copy_selected, estimate_space, remove_scratch)

METHOD = 'within-capture-block-component-200k-v2'
READABLE_METHODS = {METHOD, 'within-capture-block-component-200k-v1'}
REQUIRED = {'Source IP', 'Destination IP', 'Timestamp', 'Flow Duration', 'Protocol', 'Label'}
FORBIDDEN = {'label', 'flow id', 'source ip', 'destination ip', 'timestamp', 'inbound', 'simillarhttp', 'syn flag count', 'ack flag count'}


def dump_csv(path, header, rows):
    with Path(path).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def digest_json(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def contract(args, spec):
    cfg = json.loads(args.config.read_text(encoding='utf-8-sig'))
    if cfg.get('dataset') != spec.name:
        raise ValueError('Config dataset differs from CLI')
    excluded = cfg.get('excluded_labels', {})
    if (not isinstance(excluded, dict) or any(
            name not in spec.labels or name == 'BENIGN' or not isinstance(reason, str) or not reason.strip()
            for name, reason in excluded.items())):
        raise ValueError('excluded_labels must map known canonical attack labels to nonempty reasons; keep BENIGN')
    columns = cfg['numeric_features']
    if not columns or len(set(columns)) != len(columns) or any(
            n.casefold() in FORBIDDEN or n.casefold().startswith('unnamed:') or n == 'Protocol' for n in columns):
        raise ValueError('Use unique numeric feature allowlist without label/metadata/Protocol')
    if any(n in ('Init_Win_bytes_forward', 'Init_Win_bytes_backward', 'min_seg_size_forward',
                 'Fwd Header Length', 'Fwd Header Length.1', 'Bwd Header Length') for n in columns):
        raise ValueError('Unresolved sentinel/header features must stay outside the initial allowlist')
    for key in ('sequence_length', 'block_size', 'shard_rows'):
        if not isinstance(cfg[key], int) or cfg[key] <= 0:
            raise ValueError(f'Positive integer required: {key}')
    for key in ('session_gap_seconds', 'horizon_seconds'):
        if not math.isfinite(cfg[key]) or cfg[key] <= 0:
            raise ValueError(f'Positive finite value required: {key}')
    if cfg['sequence_length'] > cfg['block_size']:
        raise ValueError('sequence_length must not exceed block_size')
    expected = 'cicids-daytime-v1' if spec.name == 'cicids2017' else 'cicddos-local-20181201-v1'
    if cfg['time_rule'] != expected:
        raise ValueError(f'Supported explicit time_rule: {expected}')
    expected_rows=cfg.get('disk_estimate',{}).get('expected_rows')
    if expected_rows is not None and (type(expected_rows) is not int or expected_rows<=0):
        raise ValueError('disk_estimate.expected_rows must be a positive integer')
    if cfg.get('training_scope', 'offline_csv') != 'offline_csv':
        raise ValueError('This pipeline supports training_scope=offline_csv only')
    if not args.pilot and not args.estimate_only:
        for key in ('time_validation', 'feature_validation'):
            evidence = cfg.get(key, {})
            accepted_approximate = (key == 'time_validation'
                and evidence.get('status') == 'accepted_approximate'
                and cfg.get('time_semantics', {}).get('ordering') == 'approximate'
                and cfg.get('time_semantics', {}).get('timezone') == 'capture-local-naive'
                and cfg.get('time_semantics', {}).get('exact_packet_order') is False)
            provisional_offline = key == 'feature_validation' and evidence.get('status') == 'provisional'
            if (evidence.get('status') != 'verified' and not accepted_approximate and not provisional_offline) or not evidence.get('evidence'):
                raise ValueError(f'Offline run requires {key} verified, accepted approximate time, or provisional features with evidence paths; otherwise use --pilot')
            for name in evidence['evidence']:
                if not Path(name).is_file():
                    raise ValueError(f'Missing validation evidence: {name}')
    return cfg


@lru_cache(maxsize=65536)
def valid_ip(text):
    try:
        return str(ipaddress.ip_address(text))
    except ValueError:
        return None


def clean_chunk(frame, columns, spec):
    """Cell errors impute later; identity/label/time/duration errors quarantine.

    Counts are before row removal. Reason combinations form disjoint row counts.
    """
    n = len(frame)
    reasons = [set() for _ in range(n)]
    quality = Counter()
    labels = frame['Label'].str.strip().map(spec.label_mapping)
    for i in np.flatnonzero(labels.isna().to_numpy()):
        reasons[i].add('unknown_or_missing_label')
    numeric = np.empty((n, len(columns)), dtype=np.float32)
    for j, name in enumerate(columns):
        raw = frame[name].str.strip()
        missing = raw.str.casefold().isin(MISSING).to_numpy(bool)
        x = pd.to_numeric(raw.mask(missing), errors='coerce').to_numpy(float, na_value=np.nan)
        quality[name, 'missing'] += int(missing.sum())
        quality[name, 'parse_failure'] += int((np.isnan(x) & ~missing).sum())
        quality[name, 'inf'] += int(np.isinf(x).sum())
        quality[name, 'negative'] += int((np.isfinite(x) & (x < 0)).sum())
        if name in ('Source Port', 'Destination Port'):
            bad = ~missing & (~np.isfinite(x) | (x < 0) | (x > 65535) | (x != np.floor(x)))
            quality[name, 'invalid_port'] += int(bad.sum())
            x[bad] = np.nan
        x[~np.isfinite(x)] = np.nan
        with np.errstate(over='ignore', invalid='ignore'):
            values = x.astype(np.float32)
        overflow = np.isfinite(x) & ~np.isfinite(values)
        quality[name, 'float32_overflow'] += int(overflow.sum())
        values[overflow] = np.nan
        values[values == 0] = 0
        numeric[:, j] = values
    duration = pd.to_numeric(frame['Flow Duration'], errors='coerce').to_numpy(float, na_value=np.nan)
    # Int64 microsecond arithmetic must not overflow when estimating completion.
    bad_duration = ~np.isfinite(duration) | (duration < 0) | (duration != np.floor(duration)) | (duration > 10**15)
    quality['Flow Duration', 'metadata_invalid'] += int(bad_duration.sum())
    for i in np.flatnonzero(bad_duration):
        reasons[i].add('invalid_duration')
    quality['Flow Duration', 'zero'] += int((duration == 0).sum())
    protocol = pd.to_numeric(frame['Protocol'], errors='coerce').to_numpy(float, na_value=np.nan)
    bad_protocol = ~np.isfinite(protocol) | (protocol < 0) | (protocol > 255) | (protocol != np.floor(protocol))
    for i in np.flatnonzero(bad_protocol):
        reasons[i].add('invalid_protocol')
    tokens = [f'value:{int(v)}' if not bad_protocol[i] else 'invalid' for i, v in enumerate(protocol)]
    return numeric, tokens, labels.tolist(), reasons, duration, quality


def times(frame, spec):
    raw = frame['Timestamp'].str.strip()
    if spec.name == 'cicids2017':
        dt = pd.to_datetime(raw, format='%d/%m/%Y %H:%M', errors='coerce')
        second = raw.str.count(':').eq(2)
        dt.loc[second] = pd.to_datetime(raw.loc[second], format='%d/%m/%Y %H:%M:%S', errors='coerce')
        bad = dt.isna() | ~dt.dt.hour.between(1, 12) | dt.dt.hour.isin([6, 7])
        dt = dt + pd.to_timedelta(dt.dt.hour.between(1, 5).astype(int)*12, unit='h')
        dates = dt.dt.strftime('%Y-%m-%d')
        bad |= ~dates.isin(['2017-07-03','2017-07-04','2017-07-05','2017-07-06','2017-07-07'])
        resolution = np.where(second, 1_000_000, 60_000_000)
    else:
        dt = pd.to_datetime(raw, format='ISO8601', errors='coerce')
        dates = dt.dt.strftime('%Y-%m-%d')
        bad = dt.isna() | dates.ne('2018-12-01') | ~raw.str.fullmatch(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(\.\d{1,6})?')
        digits = raw.str.extract(r'\.(\d+)', expand=False).str.len().fillna(0).to_numpy(int)
        resolution = np.power(10, np.maximum(0, 6-digits))
    return dt.dt.as_unit('us').astype('int64').to_numpy(), resolution, dates.tolist(), bad.to_numpy(bool)


def sample_blocks(db, budget, benign_id, seed):
    totals = Counter(dict(db.execute('SELECT y,count(*) FROM flows GROUP BY y')))
    target = min(budget, sum(totals.values()))
    quotas = {y:0 for y in totals}
    if benign_id in quotas:
        quotas[benign_id] = min(totals[benign_id], target//4)
    remaining = target-sum(quotas.values())
    # Capped sqrt-frequency water fill. Integer residuals handled deterministically.
    while remaining:
        active=[y for y in sorted(totals) if quotas[y]<totals[y] and (y!=benign_id or len(totals)==1)]
        if not active:
            active=[y for y in sorted(totals) if quotas[y]<totals[y]]
        if not active:
            break
        weights={y:math.sqrt(totals[y]) for y in active}; denom=sum(weights.values())
        additions={y:min(totals[y]-quotas[y],max(1,int(remaining*weights[y]/denom))) for y in active}
        for y in active:
            take=min(remaining,additions[y]);quotas[y]+=take;remaining-=take
    counts=Counter();chosen=set();used=0
    def select(bid,n,hist):
        nonlocal used
        chosen.add(bid);used+=n;counts.update({int(y):v for y,v in json.loads(hist).items()})
    # Rare classes first, seeded order within each class; never slice a block.
    for y in sorted(totals,key=lambda y:(totals[y],y)):
        for bid,n,hist in db.execute('SELECT b.id,b.n,b.hist FROM block_labels l JOIN blocks b ON b.id=l.block WHERE l.y=? ORDER BY b.tie,b.id',(y,)):
            if counts[y]>=quotas[y] or used>=target:
                break
            if bid not in chosen:
                select(bid,n,hist)
    for bid,n,hist in db.execute('SELECT id,n,hist FROM blocks ORDER BY tie,id'):
        if used>=target:
            break
        if bid not in chosen:
            select(bid,n,hist)
    ordered=sorted(chosen)
    for begin in range(0,len(ordered),10000):
        db.executemany('UPDATE blocks SET chosen=1 WHERE id=?', [(b,) for b in ordered[begin:begin+10000]])
        db.commit()
    db.execute('CREATE INDEX chosen_blocks ON blocks(chosen,id)')
    db.commit()
    return totals, quotas, counts


def component_split(db, ratios, seed):
    blocks={bid:{int(y):n for y,n in json.loads(h).items()} for bid,h in db.execute('SELECT id,hist FROM blocks WHERE chosen=1')}
    parent={bid:bid for bid in blocks}
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    previous, previous_block=None,None
    for fp,bid in db.execute('SELECT f.fingerprint,f.block FROM flows f JOIN blocks b ON b.id=f.block WHERE b.chosen=1 ORDER BY f.fingerprint,f.block'):
        if fp==previous:
            a,b=find(bid),find(previous_block)
            parent[max(a,b)]=min(a,b)
        previous,previous_block=fp,bid
    hist={}
    for b,h in blocks.items():hist.setdefault(find(b),Counter()).update(h)
    totals=Counter(); groups=Counter()
    for h in hist.values():totals.update(h);groups.update(h.keys())
    remaining=groups.copy(); assigned=Counter(); support=Counter(); component_splits={}
    order=sorted(hist,key=lambda c:(min(groups[y] for y in hist[c]),-sum(hist[c].values()),hashlib.sha256(f'{seed}:{c}'.encode()).digest()))
    for c in order:
        h=hist[c]; candidates=[]
        for si,s in enumerate(SPLITS):
            feasible=True
            for y in h:
                missing=sum(support[y,t]==0 and t!=s for t in SPLITS)
                if groups[y]>=3 and missing>remaining[y]-1:feasible=False
                if support[y,'train']==0 and remaining[y]==1 and s!='train':feasible=False
            if not feasible:continue
            cost=sum(((assigned[y,s]+n)/(totals[y])-ratios[si])**2-(assigned[y,s]/totals[y]-ratios[si])**2 for y,n in h.items())
            candidates.append((cost,si,s))
        if not candidates:
            raise ValueError('Greedy whole-component split cannot preserve coverage; inspect data, never split a component')
        s=min(candidates)[2];component_splits[c]=s
        for y,n in h.items():assigned[y,s]+=n;support[y,s]+=1;remaining[y]-=1
    db.executemany('UPDATE blocks SET component=?,split=? WHERE id=?',[(find(b),component_splits[find(b)],b) for b in blocks])
    db.execute('UPDATE flows SET split=(SELECT split FROM blocks WHERE id=flows.block) WHERE block IN (SELECT id FROM blocks WHERE chosen=1)')
    db.execute('CREATE INDEX selected_flow_order ON flows(block,end,source,record) WHERE split IS NOT NULL')
    db.commit()
    return groups


def make_windows(db, cfg):
    group=None; history=deque(maxlen=cfg['sequence_length'])
    for fid,bid,split,end,y in db.execute('SELECT id,block,split,end,y FROM flows WHERE split IS NOT NULL ORDER BY block,end,source,record'):
        if bid!=group:history.clear()
        group=bid;history.append((fid,end))
        ids=[f for f,_ in history]
        db.execute('INSERT INTO windows(split,y,target,span,history,valid_length) VALUES (?,?,?,?,?,?)',
                   (split,y,fid,end-history[0][1],np.asarray(ids,dtype='<i8').tobytes(),len(ids)))
        db.execute('INSERT INTO selected(flow,split) VALUES (?,?)',(fid,split))
    db.commit()


def run(args, spec):
    cfg=contract(args,spec)
    spec=replace(spec,encoding='cp1252' if spec.name=='cicids2017' else 'utf-8-sig')
    files=[args.input] if args.input else sorted((args.data_dir or Path('data/raw')/spec.name).glob('*.csv'))
    if not files:raise FileNotFoundError('No CSV sources')
    output=args.output_dir/spec.name/'benchmark_200k'/(datetime.now().strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex[:8])
    output.mkdir(parents=True);(output/'reports').mkdir()
    reserve=lambda:check_space(output,args.min_free_gib)
    excluded=cfg.get('excluded_labels', {})
    columns=cfg['numeric_features']; label_ids={label:i for i,label in enumerate(n for n in spec.labels if n not in excluded)}
    config={**vars(args),**cfg,'method':METHOD,'padding':'left-zero-after-scaling-explicit-mask',
            'training_scope':'offline_csv','deployment_ready':False,
            'ordering':'capture,host,estimated_end,source_hash,record','ordering_quality':'approximate',
            'protocol_limit':'within-capture; not temporal/unseen-event holdout','contract_hash':digest_json(cfg)}
    write_json(output/'run_config.json',config)
    write_json(output/'label_mapping.json',{'label_to_id':label_ids,
               'raw_to_canonical':{raw:canonical for raw,canonical in spec.label_mapping.items() if canonical in label_ids},
               'excluded_labels':excluded})
    write_json(output/'label_scope.json',{'included_labels':list(label_ids),'excluded_labels':excluded,
               'filter_stage':'after label mapping, before feature cleaning/block construction/sampling/split',
               'raw_unchanged':True})
    db = scratch = None
    scratch_dir = None
    scratch_parent = (args.scratch_dir or args.output_dir/'.scratch').resolve()
    storage = {'layout':'compact-index-v2','scratch_parent':str(scratch_parent),
               'keep_scratch':args.keep_scratch,'phases':[],'fingerprint_rows_computed':0}

    def snapshot(phase):
        files = {}
        for name,path in [('manifest',output/'manifest.sqlite'),('numeric_work',output/'work_numeric.npy')]:
            if path.exists():
                files[name] = path.stat().st_size
        if scratch_dir is not None:
            for path in scratch_dir.iterdir():
                if path.is_file():
                    files['scratch:'+path.name] = path.stat().st_size
        storage['phases'].append({'phase':phase,'observed_files_bytes':files})
        write_json(output/'reports/storage_report.json',storage)

    try:
        preflight = estimate_space(args,cfg,files,output,scratch_parent)
        write_json(output/'reports/disk_preflight.json',preflight)
        print(f"Disk preflight: rows estimate={preflight['estimated_rows']:,}",flush=True)
        for volume in preflight['volumes']:
            print(f"  {volume['paths'][0]['path']}: free={volume['free_bytes']/1024**3:.2f} GiB; "
                  f"planned+reserve={volume['required_with_reserve_bytes']/1024**3:.2f} GiB",flush=True)
        if args.estimate_only:
            (output/'ESTIMATE_ONLY').write_text('Disk planning only; no raw scan/hash or benchmark.\n',encoding='utf-8')
            return output
        if not preflight['enough']:
            raise OSError('Disk preflight failed; inspect reports/disk_preflight.json before scanning raw')
        scratch_parent.mkdir(parents=True,exist_ok=True)
        scratch_dir=Path(tempfile.mkdtemp(prefix='benchmark-',dir=scratch_parent)).resolve()
        storage['scratch_directory']=str(scratch_dir)
        db=sqlite3.connect(output/'manifest.sqlite')
        db.executescript(FINAL_SCHEMA)
        scratch=sqlite3.connect(scratch_dir/'index.sqlite')
        scratch.executescript(SCRATCH_SCHEMA)
        hosts=Interner(scratch,'hosts','ip')
        captures=Interner(scratch,'captures','name',capacity=64)
        def reserve():
            check_space(output,args.min_free_gib)
            check_space(scratch_parent,args.min_free_gib)
            check_space(Path(tempfile.gettempdir()),args.min_free_gib)
        reserve()
        manifests=[]; quality_rows=[]; row_quality=[]; exclusion_rows=[]; global_counts=Counter()
        sources=sorted((source_hash(p),p) for p in files)
        if len({h for h,_ in sources})!=len(sources):
            raise ValueError('Duplicate source contents')
        for sid,(digest,path) in enumerate(sources,1):
            print(f'Indexing compact metadata: {path.name}',flush=True)
            header=normalize_header(pd.read_csv(path,nrows=0,encoding=spec.encoding).columns)
            if (REQUIRED|set(columns))-set(header):
                raise ValueError(f'Missing columns: {(REQUIRED|set(columns))-set(header)}')
            db.execute('INSERT INTO sources VALUES (?,?,?)',(sid,str(path.resolve()),digest))
            counts=Counter(); cells=Counter(); by_label=Counter(); excluded_counts=Counter()
            for frame,indices,empty in frames(path,spec,args):
                reserve();counts['empty_record']+=empty;counts['records']+=empty+len(frame)
                if frame.empty:
                    continue
                canonical=frame['Label'].str.strip().map(spec.label_mapping)
                excluded_mask=canonical.isin(excluded).to_numpy(bool)
                for label,n in canonical[excluded_mask].value_counts().items():
                    excluded_counts[label]+=int(n)
                    by_label[label,'excluded_by_scope']+=int(n)
                counts['excluded_by_scope']+=int(excluded_mask.sum())
                # Known excluded labels are scope exclusions, not invalid-label quarantines.
                # Preserve raw record offsets while resetting the filtered frame positions.
                indices=np.asarray(indices)[~excluded_mask]
                frame=frame.loc[~excluded_mask].reset_index(drop=True)
                if frame.empty:
                    continue
                # Cleaning still checks candidate features; hashes/vectors are not persisted for raw rows.
                _,_,labels,reasons,durations,q=clean_chunk(frame,columns,spec);cells.update(q)
                starts,resolutions,capture_names,badtime=times(frame,spec)
                rows=[]
                for i,record in enumerate(indices):
                    src=valid_ip(str(frame.at[i,'Source IP']).strip())
                    host=valid_ip(str(frame.at[i,'Destination IP']).strip())
                    if not src or not host:
                        reasons[i].add('invalid_ip')
                    if badtime[i]:
                        reasons[i].add('invalid_timestamp')
                    raw_label=str(frame.at[i,'Label']).strip() or '<MISSING>'
                    if reasons[i]:
                        reason='quarantine:'+ ';'.join(sorted(reasons[i]))
                        counts[reason]+=1;by_label[raw_label,reason]+=1
                        continue
                    by_label[labels[i],'kept']+=1
                    rows.append((sid,int(record),captures.get(capture_names[i]),hosts.get(host),
                                 int(starts[i])+int(durations[i]),label_ids[labels[i]]))
                scratch.executemany('INSERT INTO flows(source,record,capture,host,end,y) VALUES (?,?,?,?,?,?)',rows)
                counts['kept']+=len(rows);scratch.commit()
                print(f'  indexed {counts["records"]:,} records; kept {counts["kept"]:,}',flush=True)
            manifests.append({'source_id':sid,'path':str(path.resolve()),'sha256':digest,'encoding':spec.encoding,'counts':dict(counts)})
            quality_rows.extend((path.name,col,reason,n) for (col,reason),n in sorted(cells.items()))
            row_quality.extend((path.name,label,reason,n) for (label,reason),n in sorted(by_label.items()))
            exclusion_rows.extend((sid,path.name,label,reason,excluded_counts[label]) for label,reason in excluded.items())
            if counts['records'] != counts['empty_record']+counts['excluded_by_scope']+counts['kept']+sum(n for k,n in counts.items() if k.startswith('quarantine:')):
                raise ValueError('Cleaning row reconciliation failed')
            global_counts.update(counts)
        db.commit()
        write_json(output/'source_manifest.json',manifests)
        dump_csv(output/'reports/cleaning_summary.csv',['file','feature','cell_issue','count'],quality_rows)
        dump_csv(output/'reports/row_quality_by_label.csv',['file','label','row_status','count'],row_quality)
        dump_csv(output/'reports/excluded_labels.csv',['source_id','file','label','reason','count'],exclusion_rows)
        write_json(output/'reports/row_cleaning.json',dict(global_counts))
        if not global_counts['kept']:
            raise ValueError('No valid flows')
        snapshot('raw_metadata_indexed')
        print('Building contiguous blocks and class-aware quotas...',flush=True)
        build_blocks(scratch,cfg,args.seed,reserve)
        totals,quotas,counts=sample_blocks(scratch,args.total_samples,label_ids['BENIGN'],args.seed)
        dump_csv(output/'reports/sampling_summary.csv',['label','cleaned_rows','quota_rows','selected_rows'],
                 [(label,totals[y],quotas.get(y,0),counts[y]) for label,y in label_ids.items()])
        storage['raw_index_rows']=global_counts['kept']
        storage['raw_unique_destination_hosts']=scratch.execute('SELECT count(*) FROM hosts').fetchone()[0]
        storage['raw_blocks']=scratch.execute('SELECT count(*) FROM blocks').fetchone()[0]
        size=copy_selected(scratch,db)
        if size!=sum(counts.values()):
            raise ValueError('Selected membership transfer mismatch')
        storage['selected_rows']=size
        storage['selected_blocks']=db.execute('SELECT count(*) FROM blocks').fetchone()[0]
        snapshot('selected_metadata_copied')
        scratch.close();scratch=None
        if not args.keep_scratch:
            remove_scratch(scratch_dir,scratch_parent)
            scratch_dir=None
            storage['scratch_removed']=True
        # Only selected rows enter the second pass and predictor-component grouping.
        matrix_path=output/'work_numeric.npy'
        numeric=np.lib.format.open_memmap(matrix_path,mode='w+',dtype='float32',shape=(size,len(columns)))
        tokens_all=[];meta=[];work_rows={};offset=0
        for sid,(digest,path) in enumerate(sources,1):
            wanted={record:(fid,end,host,capture,y) for record,fid,end,host,capture,y in
                    db.execute('SELECT record,id,end,host,capture,y FROM flows WHERE source=?',(sid,))}
            print(f'Reading selected features/fingerprints: {path.name}',flush=True)
            for frame,indices,_ in frames(path,spec,args):
                reserve();positions=[i for i,r in enumerate(indices) if int(r) in wanted]
                if not positions:
                    continue
                sub=frame.iloc[positions].reset_index(drop=True)
                values,tokens,labels,reasons,durations,_=clean_chunk(sub,columns,spec)
                starts,resolutions,capture_names,badtime=times(sub,spec)
                if any(reasons) or badtime.any():
                    raise ValueError('Cleaning changed between passes')
                numeric[offset:offset+len(sub)]=values;tokens_all.extend(tokens)
                for j,i in enumerate(positions):
                    fid,end,host,capture,y=wanted[int(indices[i])]
                    src=valid_ip(str(sub.at[j,'Source IP']).strip())
                    if (not src or valid_ip(str(sub.at[j,'Destination IP']).strip())!=host
                            or int(starts[j])+int(durations[j])!=end or capture_names[j]!=capture or label_ids[labels[j]]!=y):
                        raise ValueError('Selected metadata changed between passes')
                    fingerprint=hashlib.sha256(vector_bytes(values[j])+tokens[j].encode()).digest()
                    db.execute('UPDATE flows SET src=?,start=?,resolution=?,fingerprint=? WHERE id=?',
                               (src,int(starts[j]),int(resolutions[j]),fingerprint,fid))
                    storage['fingerprint_rows_computed']+=1
                    meta.append((fid,sid,int(indices[i]),str(sub.at[j,'Timestamp']),str(sub.at[j,'Label'])))
                    work_rows[fid]=offset+j
                offset+=len(sub)
            if source_hash(path)!=digest:
                raise ValueError('Source changed during run')
            db.commit()
        if offset!=size or db.execute('SELECT 1 FROM flows WHERE fingerprint IS NULL LIMIT 1').fetchone():
            raise ValueError('Selected feature/fingerprint reread mismatch')
        print('Connecting selected predictor-equivalent blocks and splitting components...',flush=True)
        groups=component_split(db,args.ratios,args.seed)
        make_windows(db,cfg)
        support=Counter({(s,y):n for s,y,n in db.execute('SELECT split,y,count(*) FROM windows GROUP BY split,y')})
        split_groups={(s,y):n for s,y,n in db.execute('SELECT b.split,l.y,count(DISTINCT b.component) FROM blocks b JOIN block_labels l ON l.block=b.id WHERE b.chosen=1 GROUP BY b.split,l.y')}
        dump_csv(output/'reports/split_support.csv',['split','label','rows','split_components','selected_components_total'],
                 [(s,label,support[s,y],split_groups.get((s,y),0),groups[y]) for s in SPLITS for label,y in label_ids.items()])
        coverage=list(db.execute('SELECT split,valid_length,count(*),min(span)/1e6,max(span)/1e6,avg(span)/1e6 FROM windows GROUP BY split,valid_length'))
        dump_csv(output/'reports/history_coverage.csv',['split','valid_length','targets','min_span_seconds','max_span_seconds','mean_span_seconds'],coverage)
        size=sum(support.values()); split_counts={s:sum(support[s,y] for y in label_ids.values()) for s in SPLITS}
        missing=[(s,label) for s in SPLITS for label,y in label_ids.items() if not support[s,y]]
        write_json(output/'reports/data_gate.json',{'actual_rows':size,'requested_rows':args.total_samples,'splits':split_counts,'missing_class_support':missing})
        if not all(split_counts.values()):raise ValueError('Empty split; increase pilot scope or inspect components')
        if not args.pilot and (missing or abs(size-args.total_samples)>0.02*args.total_samples):
            raise ValueError('Offline data gate failed: inspect support/row tolerance; no OFFLINE_COMPLETED marker')
        db.executemany('UPDATE selected SET local_row=? WHERE flow=?', [(row,fid) for fid,row in work_rows.items()])
        db.commit()
        train_count=split_counts['train']
        if train_count*(len(columns)+260)*8*6>args.max_fit_gib*1024**3:
            raise MemoryError('Fit allocation estimate exceeds --max-fit-gib')
        train_ix=[r[0] for r in db.execute("SELECT local_row FROM selected WHERE split='train' ORDER BY local_row")]
        processor=fit_processor(numeric[train_ix],[tokens_all[i] for i in train_ix],columns)
        with (output/'preprocessor.pkl').open('wb') as f:pickle.dump(processor,f)
        write_json(output/'feature_schema.json',{'features':processor.feature_columns,'numeric_columns':columns,
                   'dtype':'float32','stored':'imputed_encoded_unscaled','fit_rows':len(train_ix),'fit_scope':'all train target rows only'})
        write_json(output/'history_schema.json',{'features':[f'{agg}:{n}' for agg in ['last','mean','std','min','max'] for n in processor.feature_columns]+['span_seconds','valid_count'],'std_ddof':0,'mask_policy':'valid tokens only'})
        (output/'flow_shards').mkdir(); shards=[]
        for split in SPLITS:
            offsets=[r[0] for r in db.execute('SELECT local_row FROM selected WHERE split=? ORDER BY local_row',(split,))]
            for begin in range(0,len(offsets),cfg['shard_rows']):
                reserve();ix=offsets[begin:begin+cfg['shard_rows']];shard=len(shards)
                features=f'flow_shards/features_{shard:06d}.npy';metadata=f'flow_shards/metadata_{shard:06d}.csv'
                np.save(output/features,processor.transform(numeric[ix],[tokens_all[i] for i in ix]),allow_pickle=False)
                rows=[]
                for local,i in enumerate(ix):
                    fid,sid,record,raw,label=meta[i]
                    extra=db.execute('SELECT f.capture,f.src,f.host,f.start,f.end,f.resolution,f.y,f.block,b.component FROM flows f JOIN blocks b ON b.id=f.block WHERE f.id=?',(fid,)).fetchone()
                    rows.append([fid,f'{sources[sid-1][0]}:{record}',sid,record,raw,label,*extra,split])
                    db.execute('UPDATE selected SET shard=?,local_row=? WHERE flow=?',(shard,local,fid))
                dump_csv(output/metadata,['flow_id','row_id','source_id','record_index','timestamp_raw','label_raw','capture_id','source_ip','destination_host','start_us','end_estimate_us','resolution_us','label_id','block_id','component_id','split'],rows)
                shards.append([shard,split,features,metadata,len(ix),source_hash(output/features),source_hash(output/metadata)])
        dump_csv(output/'shards.csv',['shard_id','split','features','metadata','rows','features_sha256','metadata_sha256'],shards)
        db.commit()
        dump_csv(output/'common_targets.csv',['window_id','split','label_id','target_row_id'],
                 [(w,s,y,f'{h}:{r}') for w,s,y,h,r in db.execute('SELECT w.id,w.split,w.y,so.hash,f.record FROM windows w JOIN flows f ON f.id=w.target JOIN sources so ON so.id=f.source ORDER BY w.id')])
        # Structural invariants are gates, not optional diagnostics.
        checks={'one_target_per_stored_flow':db.execute('SELECT count(*) FROM selected').fetchone()[0]==size,
                'no_predictor_cross_split':not db.execute('SELECT 1 FROM flows WHERE split IS NOT NULL GROUP BY fingerprint HAVING count(DISTINCT split)>1 LIMIT 1').fetchone(),
                'no_component_cross_split':not db.execute('SELECT 1 FROM blocks WHERE chosen=1 GROUP BY component HAVING count(DISTINCT split)>1 LIMIT 1').fetchone(),
                'train_fit_count':int(processor.scaler.n_samples_seen_)==train_count,
                'all_exported':not db.execute('SELECT 1 FROM selected WHERE shard IS NULL LIMIT 1').fetchone()}
        selected_meta={fid:(block,split,end) for fid,block,split,end in db.execute('SELECT id,block,split,end FROM flows WHERE split IS NOT NULL')}
        for target,span,blob,m in db.execute('SELECT target,span,history,valid_length FROM windows'):
            ids=np.frombuffer(blob,dtype='<i8')
            if not 1<=m<=cfg['sequence_length'] or len(ids)!=m or ids[-1]!=target or span>cfg['horizon_seconds']*1e6:
                raise ValueError('Window invariant failed')
            block,split,end=selected_meta[target]
            history_meta=[selected_meta[int(fid)] for fid in ids]
            ends=[r[2] for r in history_meta]
            if (any(b!=block or s!=split for b,s,_ in history_meta)
                    or any(t>end for t in ends) or ends!=sorted(ends)
                    or any(b-a>cfg['session_gap_seconds']*1e6 for a,b in zip(ends,ends[1:]))
                    or span!=ends[-1]-ends[0] or len(set(ids))!=m):
                raise ValueError('History isolation/order/gap invariant failed')
        checks['history_block_split_order_gap_span']=True
        if not all(checks.values()):raise ValueError(f'Leakage checks failed: {checks}')
        checks.update({'config_hash':digest_json(config),'common_targets_sha256':source_hash(output/'common_targets.csv'),
                       'feature_schema_sha256':source_hash(output/'feature_schema.json'),
                       'source_manifest_sha256':source_hash(output/'source_manifest.json'),
                       'window_config_hash':digest_json({k:cfg[k] for k in ('sequence_length','block_size','session_gap_seconds','horizon_seconds','time_rule')}),
                       'window_contract':'one per flow; same block/split; no extra raw history'})
        write_json(output/'reports/leakage_checks.json',checks)
        write_json(output/'window_config.json',{k:cfg[k] for k in ('sequence_length','block_size','session_gap_seconds','horizon_seconds','time_rule')})
        numeric.flush();del numeric;matrix_path.unlink()
        (output/'reports/preprocessing_report.md').write_text(
            f'# Benchmark 200k preprocessing\n\nMethod: {METHOD}\n\nRows: {size}; splits: {split_counts}.\n\nClasses: {len(label_ids)}; excluded labels: {list(excluded)}. See label_scope.json and reports/excluded_labels.csv (before feature cleaning).\n\nMissing support: {missing}.\n\nPilot: {args.pilot}. Within-capture group benchmark; not temporal/unseen-event evaluation.\n\nTraining scope: offline CSV. Deployment ready: false; Linux verification deferred.\n\nSee readiness.json, sampling_summary, row_cleaning, split_support, history_coverage, leakage_checks and source manifest.\n',encoding='utf-8')
        db.commit()
        db.close();db=None
        snapshot('export_completed')
        write_json(output/'reports/readiness.json', {
            'training_scope': 'offline_csv', 'offline_training_ready': not args.pilot,
            'deployment_ready': False,
            'feature_validation_status': cfg.get('feature_validation', {}).get('status'),
            'time_validation_status': cfg.get('time_validation', {}).get('status'),
            'reason': 'Linux extractor parity and deployment integration require separate verification.'})
        marker='PILOT_COMPLETED' if args.pilot else 'OFFLINE_COMPLETED'
        (output/marker).write_text('Inspect reports and frozen contracts before training.\n',encoding='utf-8')
        print(f'Saved benchmark: {output}',flush=True)
        return output
    except Exception as exc:
        write_json(output/'FAILED.json',{'type':type(exc).__name__,'error':str(exc)})
        raise
    finally:
        work_array=locals().get('numeric')
        if work_array is not None:
            work_array.flush()
            work_array._mmap.close()
        if db is not None:db.close()
        if scratch is not None:scratch.close()
        if scratch_dir is not None:
            if not args.keep_scratch:
                remove_scratch(scratch_dir,scratch_parent)
                storage['scratch_removed']=True
            else:
                storage['scratch_removed']=False
        write_json(output/'reports/storage_report.json',storage)


def iter_benchmark_batches(run_dir, split, representation='sequence', batch_size=128, scaled=False, allow_pilot=False):
    """Yield (X, mask, y, target_row_ids); flow/history also carry sequence mask.

    sequence [B,F,L], flow [B,F], history [B,5F+2]; history must be unscaled.
    """
    root=Path(run_dir)
    if split not in SPLITS or representation not in ('sequence','flow','history') or batch_size<=0:
        raise ValueError('Invalid loader arguments')
    if (root/'FAILED.json').exists():
        raise ValueError('Failed run cannot be used for training')
    if not any((root/m).exists() for m in ('COMPLETED', 'OFFLINE_COMPLETED')) and not (allow_pilot and (root/'PILOT_COMPLETED').exists()):
        raise ValueError('Incomplete run or pilot access not enabled')
    if scaled and representation=='history':raise ValueError('History needs a separate train-only scaler')
    cfg=json.loads((root/'run_config.json').read_text(encoding='utf-8'))
    if cfg.get('method') not in READABLE_METHODS:raise ValueError('Not a benchmark-200k run')
    with (root/'preprocessor.pkl').open('rb') as f:processor=pickle.load(f)
    with (root/'shards.csv').open(encoding='utf-8',newline='') as f:
        names={int(r['shard_id']):r['features'] for r in csv.DictReader(f)}
    db=sqlite3.connect((root/'manifest.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
    arrays={}
    try:
        # Only the compact selected set is cached; never materialize raw index/features.
        lookup={fid:(shard,local,s,b) for fid,shard,local,s,b in db.execute('SELECT s.flow,s.shard,s.local_row,s.split,f.block FROM selected s JOIN flows f ON f.id=s.flow')}
        cursor=db.execute('SELECT w.y,w.span,w.history,so.hash,f.record,f.block FROM windows w JOIN flows f ON f.id=w.target JOIN sources so ON so.id=f.source WHERE w.split=? ORDER BY w.id',(split,))
        while rows:=cursor.fetchmany(batch_size):
            tensors=[];masks=[];ys=[];ids_out=[]
            for y,span,blob,digest,record,block in rows:
                values=[]
                for fid in np.frombuffer(blob,dtype='<i8'):
                    shard,local,s,b=lookup[int(fid)]
                    if s!=split or b!=block:raise ValueError('History crosses block/split')
                    if shard not in arrays:arrays[shard]=np.load(root/names[shard],mmap_mode='r',allow_pickle=False)
                    values.append(np.array(arrays[shard][local],copy=True))
                matrix=np.stack(values);m=len(values);length=cfg['sequence_length']
                mask=np.arange(length)>=length-m
                if scaled:matrix=processor.scaled(matrix)
                if representation=='sequence':
                    vector=np.zeros((matrix.shape[1],length),dtype=np.float32);vector[:,-m:]=matrix.T
                elif representation=='flow':vector=matrix[-1]
                else:
                    # Float64 reductions prevent overflow while aggregating finite float32 values.
                    v=matrix.astype(np.float64)
                    vector=np.concatenate([v[-1],v.mean(0),v.std(0),v.min(0),v.max(0),[span/1e6,m]])
                if not np.isfinite(vector).all():raise ValueError('Nonfinite loader output')
                tensors.append(vector);masks.append(mask);ys.append(y);ids_out.append(f'{digest}:{record}')
            output=np.asarray(tensors,dtype=np.float32)
            if not np.isfinite(output).all():raise ValueError('Loader float32 overflow')
            yield output,np.asarray(masks,dtype=bool),np.asarray(ys,dtype=np.int64),ids_out
    finally:
        for arr in arrays.values():arr._mmap.close()
        db.close()
