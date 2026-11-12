"""Compact temporary metadata index and disk preflight for benchmark-200k."""
from collections import Counter, OrderedDict
import hashlib
import json
import math
from pathlib import Path
import shutil
import sqlite3
import tempfile

import numpy as np

GIB = 1024**3
SCRATCH_SCHEMA = """
PRAGMA cache_size=-32768;
PRAGMA temp_store=FILE;
CREATE TABLE captures(id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE hosts(id INTEGER PRIMARY KEY, ip TEXT UNIQUE);
CREATE TABLE flows(id INTEGER PRIMARY KEY, source INTEGER, record INTEGER,
                   capture INTEGER, host INTEGER, end INTEGER, y INTEGER);
CREATE TABLE blocks(id INTEGER PRIMARY KEY, n INTEGER, hist TEXT, tie BLOB,
                    chosen INTEGER DEFAULT 0, members BLOB);
CREATE TABLE block_labels(block INTEGER, y INTEGER, n INTEGER, PRIMARY KEY(block,y));
"""
FINAL_SCHEMA = """
PRAGMA cache_size=-32768;
PRAGMA temp_store=FILE;
CREATE TABLE sources(id INTEGER PRIMARY KEY, path TEXT, hash TEXT UNIQUE);
CREATE TABLE hosts(id INTEGER PRIMARY KEY, ip TEXT UNIQUE);
CREATE TABLE flows(id INTEGER PRIMARY KEY, source INTEGER, record INTEGER, capture TEXT,
 host TEXT, src TEXT, start INTEGER, end INTEGER, resolution INTEGER, y INTEGER,
 fingerprint BLOB, block INTEGER, split TEXT, host_id INTEGER, UNIQUE(source,record));
CREATE TABLE blocks(id INTEGER PRIMARY KEY, n INTEGER, hist TEXT, tie BLOB,
 chosen INTEGER DEFAULT 1, component INTEGER, split TEXT);
CREATE TABLE block_labels(block INTEGER, y INTEGER, n INTEGER, PRIMARY KEY(block,y));
CREATE TABLE windows(id INTEGER PRIMARY KEY, split TEXT, y INTEGER, target INTEGER UNIQUE,
 span INTEGER, history BLOB, valid_length INTEGER);
CREATE TABLE selected(flow INTEGER PRIMARY KEY, split TEXT, shard INTEGER, local_row INTEGER);
"""


class Interner:
    """Bounded Python cache; the UNIQUE SQLite registry owns identity."""
    def __init__(self, db, table, column, capacity=65536):
        self.db, self.table, self.column = db, table, column
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, value):
        if value in self.cache:
            self.cache.move_to_end(value)
            return self.cache[value]
        # table/column names are fixed internal call-site constants, never user input.
        row = self.db.execute(f'SELECT id FROM {self.table} WHERE {self.column}=?', (value,)).fetchone()
        ident = row[0] if row else self.db.execute(
            f'INSERT INTO {self.table}({self.column}) VALUES (?)', (value,)).lastrowid
        self.cache[value] = ident
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)
        return ident


def build_blocks(db, cfg, seed, reserve):
    """Store each flow ID once in block membership; never UPDATE all raw rows."""
    db.execute('CREATE INDEX flow_order ON flows(capture,host,end,source,record)')
    db.commit()
    ids, hist = [], Counter()
    group = first = last = None
    block_count = 0

    def flush():
        nonlocal block_count
        if not ids:
            return
        tie = hashlib.sha256(f'{seed}:{ids[0]}'.encode()).digest()
        bid = db.execute('INSERT INTO blocks(n,hist,tie,members) VALUES (?,?,?,?)',
                         (len(ids), json.dumps(dict(hist)), tie, np.asarray(ids,dtype='<i8').tobytes())).lastrowid
        db.executemany('INSERT INTO block_labels VALUES (?,?,?)', [(bid,y,n) for y,n in hist.items()])
        block_count += 1
        # No updates to rows traversed by this SELECT; commits bound the rollback journal.
        if block_count % 10000 == 0:
            db.commit()
            reserve()

    gap = cfg['session_gap_seconds']*1e6
    horizon = cfg['horizon_seconds']*1e6
    query = 'SELECT id,capture,host,end,y FROM flows ORDER BY capture,host,end,source,record'
    for i,(fid,capture,host,end,y) in enumerate(db.execute(query)):
        if i % 100000 == 0:
            reserve()
        if ids and ((capture,host)!=group or end-last>gap or end-first>horizon or len(ids)>=cfg['block_size']):
            flush()
            ids, hist = [], Counter()
        if not ids:
            first = end
        ids.append(fid)
        hist[y] += 1
        group, last = (capture,host), end
    flush()
    db.commit()
    db.execute('CREATE INDEX block_label_order ON block_labels(y,block)')
    db.commit()


def copy_selected(scratch, final):
    """Copy selected blocks/metadata only. Fingerprints arrive on the CSV reread."""
    selected_count = 0
    for bid,n,hist,tie,blob in scratch.execute('SELECT id,n,hist,tie,members FROM blocks WHERE chosen=1 ORDER BY id'):
        ids = np.frombuffer(blob,dtype='<i8').tolist()
        if len(ids)!=n:
            raise ValueError('Block membership count mismatch')
        final.execute('INSERT INTO blocks(id,n,hist,tie) VALUES (?,?,?,?)',(bid,n,hist,tie))
        final.executemany('INSERT INTO block_labels VALUES (?,?,?)',
                          [(bid,int(y),count) for y,count in json.loads(hist).items()])
        # Chunk below SQLite's conservative historical variable limit.
        for begin in range(0,len(ids),500):
            chunk=ids[begin:begin+500]
            placeholders=','.join('?' for _ in chunk)
            rows=scratch.execute(f'SELECT f.id,f.source,f.record,c.name,h.ip,f.end,f.y,f.host '
                                 f'FROM flows f JOIN captures c ON c.id=f.capture JOIN hosts h ON h.id=f.host '
                                 f'WHERE f.id IN ({placeholders})',chunk).fetchall()
            if len(rows)!=len(chunk):
                raise ValueError('Block references a missing raw flow')
            for fid,source,record,capture,host,end,y,host_id in rows:
                final.execute('INSERT OR IGNORE INTO hosts VALUES (?,?)',(host_id,host))
                final.execute('INSERT INTO flows(id,source,record,capture,host,end,y,block,host_id) '
                              'VALUES (?,?,?,?,?,?,?,?,?)',(fid,source,record,capture,host,end,y,bid,host_id))
            selected_count+=len(rows)
    final.commit()
    return selected_count


def _existing(path):
    path=Path(path).resolve()
    while not path.exists():
        path=path.parent
    return path


def _volume(path):
    existing=_existing(path)
    return f'{existing.anchor.casefold()}:{existing.stat().st_dev}'


def estimate_space(args, cfg, files, output, scratch_parent):
    """Planning estimate with stated assumptions, not a measured peak guarantee.

    Upper scenarios include singleton blocks and one distinct destination per row.
    Configured row counts are hints, not a hard bound on CSV records.
    """
    hint=cfg.get('disk_estimate',{}).get('expected_rows')
    if not args.all_rows:
        rows=len(files)*args.nrows
        basis='per-file --nrows upper scope'
    elif isinstance(hint,int) and hint>0:
        rows=hint
        basis='configured expected_rows; recheck if source manifest changes'
    else:
        rows=sum(p.stat().st_size for p in files)
        basis='conservative byte-count row upper bound; set disk_estimate.expected_rows after audit'
    selected=min(args.total_samples+cfg['block_size'],rows)
    final_bytes=selected*3072
    temp_bytes=rows*48
    scenarios=[]
    for mean in sorted({1,8,cfg['block_size']}):
        blocks=math.ceil(rows/mean)
        # Coefficients include table/index page overhead; registry uses worst-case unique IPs.
        raw=rows*104
        registry=rows*80
        membership=rows*8
        block_store=blocks*176
        scratch_peak=math.ceil((raw+registry+membership+block_store)*1.25)+128*1024**2
        scenarios.append({'mean_flows_per_block':mean,'blocks':blocks,'raw_table_and_order_bytes':raw,
                          'worst_case_host_registry_bytes':registry,'block_members_bytes':membership,
                          'block_tables_and_indexes_bytes':block_store,'scratch_peak_planning_bytes':scratch_peak})
    scratch_bytes=max(s['scratch_peak_planning_bytes'] for s in scenarios)
    requests=[('output',output,final_bytes),('scratch',scratch_parent,scratch_bytes),
              ('sqlite_temp',Path(tempfile.gettempdir()),temp_bytes)]
    volumes={}
    for purpose,path,amount in requests:
        key=_volume(path)
        item=volumes.setdefault(key,{'paths':[],'required_work_bytes':0,'free_bytes':shutil.disk_usage(_existing(path)).free})
        item['paths'].append({'purpose':purpose,'path':str(Path(path).resolve()),'estimated_bytes':amount})
        item['required_work_bytes']+=amount
    reserve=math.ceil(args.min_free_gib*GIB)
    for item in volumes.values():
        item['reserve_bytes']=reserve
        item['required_with_reserve_bytes']=item['required_work_bytes']+reserve
        item['enough']=item['free_bytes']>=item['required_with_reserve_bytes']
    return {'estimated_rows':rows,'row_estimate_basis':basis,'selected_row_allowance':selected,
            'method':'compact-index-v2 planning coefficients; 25% scratch margin + 128MiB journal; not measured full peak',
            'scenarios':scenarios,'volumes':list(volumes.values()),'enough':all(v['enough'] for v in volumes.values()),
            'temp_location_note':'Python temp directory is a planning proxy for SQLite OS temp location; monitor actual TEMP.',
            'limits':'No feature vectors/fingerprints in raw scratch. Counts/host diversity/fragmentation may differ; runtime reserve checks remain required.'}


def remove_scratch(directory, parent):
    """Remove only known files in the unique scratch directory owned by this run."""
    directory, parent=Path(directory).resolve(),Path(parent).resolve()
    if directory.parent!=parent or not directory.name.startswith('benchmark-'):
        raise ValueError('Scratch cleanup outside the owned run directory')
    for name in ('index.sqlite','index.sqlite-journal','index.sqlite-wal','index.sqlite-shm'):
        (directory/name).unlink(missing_ok=True)
    directory.rmdir()  # Refuse unknown files instead of recursive deletion.
