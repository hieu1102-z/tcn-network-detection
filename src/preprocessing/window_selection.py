"""Label-blind, seeded allocation of contiguous windows across source/host/time.

Candidate blocks store the union of flow IDs, not L repeated IDs per window.
Changing labels alone never changes the chosen targets.
"""
from collections import Counter, deque
import csv
import hashlib
import json

import numpy as np

from .common import SPLITS


POLICY = 'equal-capacity-waterfill source -> host -> time-bin; seeded block ordering; v2'


def priority(seed, key):
    return hashlib.sha256(json.dumps([seed, key], sort_keys=True).encode()).digest()


def allocate(capacities, budget, seed, context):
    """Equal quotas, capped by availability, redistributing unused quota."""
    result = {key: 0 for key in capacities}
    active = sorted((key for key, n in capacities.items() if n > 0),
                    key=lambda key: priority(seed, [context, key]))
    remaining = min(budget, sum(capacities.values()))
    while remaining and active:
        share, extra = divmod(remaining, len(active))
        for i, key in enumerate(active):
            count = min(capacities[key]-result[key], share+(i < extra))
            result[key] += count
            remaining -= count
        active = [key for key in active if result[key] < capacities[key]]
    return result


def select_windows(db, args, budgets, reserve):
    db.executescript('''
        CREATE TABLE candidate_blocks(id INTEGER PRIMARY KEY, source INTEGER,
            split TEXT, capture TEXT, host TEXT, time_bin INTEGER, n INTEGER, flows BLOB);
        CREATE TABLE eligible_support(split TEXT,source INTEGER,host TEXT,time_bin INTEGER,
            y INTEGER,n INTEGER,PRIMARY KEY(split,source,host,time_bin,y));
        CREATE TABLE selected_blocks(block INTEGER PRIMARY KEY, target_offset INTEGER,n INTEGER);
    ''')
    eligible = Counter()
    excluded = Counter()
    length = args.sequence_length
    bin_us = args.selection_bin_seconds * 1_000_000
    for split in SPLITS:
        for sid, in db.execute('SELECT DISTINCT source FROM flows ORDER BY source').fetchall():
            history = deque(maxlen=length)
            group = last = block_bin = None
            block_ids, block_labels = [], Counter()
            block_n = 0

            def flush():
                nonlocal block_n, block_ids, block_labels
                if not block_n:
                    return
                capture, host = group
                db.execute('INSERT INTO candidate_blocks(source,split,capture,host,time_bin,n,flows) VALUES (?,?,?,?,?,?,?)',
                           (sid,split,capture,host,block_bin,block_n,np.asarray(block_ids,dtype='<i8').tobytes()))
                db.executemany('''INSERT INTO eligible_support VALUES (?,?,?,?,?,?)
                    ON CONFLICT(split,source,host,time_bin,y) DO UPDATE SET n=n+excluded.n''',
                    [(split,sid,host,block_bin,y,n) for y,n in block_labels.items()])
                block_n, block_ids, block_labels = 0, [], Counter()

            rows = db.execute('SELECT id,capture,host,end,y FROM flows WHERE source=? AND split=? ORDER BY capture,host,end,record', (sid,split))
            for index,(fid,capture,host,end,y) in enumerate(rows):
                if index % 25000 == 0:
                    reserve()
                if group != (capture,host) or (last is not None and end-last > args.session_gap_seconds*1e6):
                    flush()
                    history.clear()
                group, last = (capture,host), end
                history.append((fid,end))
                if len(history)<length or end-history[0][1] > args.horizon_seconds*1e6:
                    flush()
                    excluded[split,y,'insufficient_history' if len(history)<length else 'span_above_horizon'] += 1
                    continue
                current_bin = end//bin_us
                if block_n and (block_bin != current_bin or block_n >= args.selection_block_windows):
                    flush()
                if not block_n:
                    block_bin = current_bin
                    block_ids = [item[0] for item in history]
                else:
                    block_ids.append(fid)
                block_n += 1
                block_labels[y] += 1
                eligible[split,y] += 1
            flush()
            db.commit()
    db.execute('CREATE INDEX blocks_strata ON candidate_blocks(split,source,host,time_bin)')
    # Hierarchical quotas prevent an early lexical host or one high-rate time
    # interval from consuming the whole budget. Labels are not queried here.
    for split,budget in zip(SPLITS,budgets):
        sources = dict(db.execute('SELECT source,sum(n) FROM candidate_blocks WHERE split=? GROUP BY source',(split,)))
        for sid,source_quota in allocate(sources,budget,args.seed,split).items():
            hosts = dict(db.execute('SELECT host,sum(n) FROM candidate_blocks WHERE split=? AND source=? GROUP BY host',(split,sid)))
            for host,host_quota in allocate(hosts,source_quota,args.seed,[split,sid]).items():
                if not host_quota:
                    continue
                bins = dict(db.execute('SELECT time_bin,sum(n) FROM candidate_blocks WHERE split=? AND source=? AND host=? GROUP BY time_bin',(split,sid,host)))
                for time_bin,quota in allocate(bins,host_quota,args.seed,[split,sid,host]).items():
                    if not quota:
                        continue
                    blocks = db.execute('SELECT id,n FROM candidate_blocks WHERE split=? AND source=? AND host=? AND time_bin=?',(split,sid,host,time_bin)).fetchall()
                    blocks.sort(key=lambda row: priority(args.seed,['block',split,sid,host,time_bin,row[0]]))
                    for bid,count in blocks:
                        if not quota:
                            break
                        take = min(quota,count)
                        # A partial block is a seeded contiguous slice, not a
                        # random collection of isolated target windows.
                        begin = int.from_bytes(priority(args.seed,['offset',bid]),'big') % (count-take+1)
                        blob = db.execute('SELECT flows FROM candidate_blocks WHERE id=?',(bid,)).fetchone()[0]
                        ids = np.frombuffer(blob,dtype='<i8')
                        db.execute('INSERT INTO selected_blocks VALUES (?,?,?)',(bid,begin,take))
                        for j in range(begin,begin+take):
                            window = ids[j:j+length]
                            first = db.execute('SELECT end FROM flows WHERE id=?',(int(window[0]),)).fetchone()[0]
                            end,y = db.execute('SELECT end,y FROM flows WHERE id=?',(int(window[-1]),)).fetchone()
                            db.execute('INSERT INTO windows(split,y,target,span,history) VALUES (?,?,?,?,?)',
                                       (split,y,int(window[-1]),end-first,window.tobytes()))
                            db.executemany('INSERT OR IGNORE INTO selected(flow,split) VALUES (?,?)',[(int(fid),split) for fid in window])
                        quota -= take
                reserve()
            db.commit()
    return eligible, excluded


def coverage_reports(db, output, labels, eligible, excluded):
    flows = {(s,y):n for s,y,n in db.execute('SELECT split,y,count(*) FROM flows WHERE split IS NOT NULL GROUP BY split,y')}
    selected = {(s,y):n for s,y,n in db.execute('SELECT split,y,count(*) FROM windows GROUP BY split,y')}
    with (output/'selection_coverage.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['split','label','flows_after_split_purge','eligible_windows','selected_windows',
                         'insufficient_history','span_above_horizon','eligible_not_selected','coverage_status'])
        for split in SPLITS:
            for label,y in labels.items():
                before,valid,after = flows.get((split,y),0),eligible[split,y],selected.get((split,y),0)
                status = ('absent_after_split_purge' if not before else 'no_eligible_windows' if not valid
                          else 'lost_at_budget_selection' if not after else 'represented')
                writer.writerow([split,label,before,valid,after,excluded[split,y,'insufficient_history'],
                                 excluded[split,y,'span_above_horizon'],valid-after,status])
                if before != valid+excluded[split,y,'insufficient_history']+excluded[split,y,'span_above_horizon']:
                    raise ValueError('Window eligibility accounting mismatch')
    with (output/'selection_strata.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['split','source_id','destination_host','time_bin_start_us','eligible_windows','selected_windows'])
        # A selected block is wholly within one target time bin; its history may
        # begin in the preceding bin but never in a different session or split.
        query='''SELECT b.split,b.source,b.host,b.time_bin,sum(b.n),sum(COALESCE(s.n,0))
          FROM candidate_blocks b LEFT JOIN selected_blocks s ON s.block=b.id
          GROUP BY b.split,b.source,b.host,b.time_bin ORDER BY b.split,b.source,b.host,b.time_bin'''
        bin_seconds = json.loads((output/'run_config.json').read_text(encoding='utf-8'))['selection_bin_seconds']
        for split,sid,host,time_bin,before,after in db.execute(query):
            writer.writerow([split,sid,host,time_bin*bin_seconds*1_000_000,before,after])
    return selected
