"""Audit candidate splits from a flow-sequence SQLite index; never train models.

Uses Python standard library only. Source index is opened read-only. Candidate
assignments live in a temporary SQLite file and do not change the processed run.
"""
import argparse
from collections import Counter, deque
from contextlib import closing
from datetime import datetime, timedelta
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import time

SPLITS = ('train', 'validation', 'test')


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def local_time(us):
    # These are local-naive epoch offsets, not UTC times.
    return (datetime(1970, 1, 1) + timedelta(microseconds=us)).isoformat(' ')


def reserve(path, minimum):
    if shutil.disk_usage(path).free < minimum * 1024**3:
        raise OSError(f'Free disk space below {minimum} GiB')


def eligibility(rows, length, gap_us, horizon_us):
    """Caller orders rows by source/capture/host/segment/end/record.

    Each interval between split transitions has a distinct segment. Repeated
    train blocks cannot silently share history through a validation/test block.
    """
    counts, short, long = Counter(), Counter(), Counter()
    group = previous = None
    history = deque(maxlen=length)
    for source, capture, host, segment, end, record, y, split in rows:
        key = (source, capture, host, segment, split)
        if key != group or (previous is not None and end-previous > gap_us):
            history.clear()
        group, previous = key, end
        history.append(end)
        if len(history) < length:
            short[split, y] += 1
        elif end-history[0] > horizon_us:
            long[split, y] += 1
        else:
            counts[split, y] += 1
    return counts, short, long


def candidate_intervals(low, high, width_us, phase):
    """Consecutive fixed-width blocks, train/validation/test rotation.

    Candidate time allocation is approximately 1:1:1, unlike the existing
    70/15/15 holdout. Later sample budgets are separate from time allocation.
    Phase is fixed from source hash and seed, independent of labels/support.
    """
    result = []
    start, index = low, 0
    while start <= high:
        end = min(start+width_us, high+1)
        result.append((index, SPLITS[(index+phase) % 3], start, end))
        start, index = end, index+1
    return result


def summarize(name, rows, support, eligible, short, long, labels, minimum, purged, duplicates):
    records = []
    for split in SPLITS:
        for y, label in labels.items():
            n = support[split, y]
            e = eligible[split, y]
            assert n == e+short[split,y]+long[split,y]
            status = ('absent_after_split_purge' if not n else 'no_eligible_windows' if not e
                      else 'below_min_support' if e < minimum else 'supported')
            records.append(dict(candidate=name, split=split, label=label,
                                flows=n, eligible_windows=e, insufficient_history=short[split,y],
                                span_above_horizon=long[split,y], status=status))
    missing = {s:[label for y,label in labels.items() if not eligible[s,y]] for s in SPLITS}
    weak = {s:[label for y,label in labels.items() if eligible[s,y] < minimum] for s in SPLITS}
    unseen = {s:[label for y,label in labels.items() if eligible[s,y] and not eligible['train',y]]
              for s in ('validation','test')}
    summary = dict(candidate=name, flows=rows, purged_or_unassigned=purged,
                   cross_split_duplicate_rows_removed=duplicates,
                   eligible_windows={s:sum(n for (sp,y),n in eligible.items() if sp==s) for s in SPLITS},
                   represented_classes={s:sum(eligible[s,y] > 0 for y in labels) for s in SPLITS},
                   missing_classes=missing, below_min_support=weak, heldout_classes_without_train=unseen,
                   presence_gate=not any(missing.values()), min_support_gate=not any(weak.values()),
                   closed_set_observed_gate=not any(unseen.values()),
                   all_classes_min_support_gate=not any(weak.values()) and not any(unseen.values()))
    return records, summary


def run(args):
    started = time.monotonic()
    run_dir = args.run_dir.resolve()
    source_path = run_dir/'windows_manifest.sqlite'
    config = json.loads((run_dir/'run_config.json').read_text(encoding='utf-8'))
    label_map = json.loads((run_dir/'label_mapping.json').read_text(encoding='utf-8'))['label_to_id']
    labels = {int(y):label for label,y in label_map.items()}
    length = args.sequence_length if args.sequence_length is not None else config['sequence_length']
    gap_us = int(config['session_gap_seconds']*1e6)
    horizon_us = int(config['horizon_seconds']*1e6)
    output = args.output_dir or run_dir.parents[4]/'private/note'/('split-feasibility-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    output = output.resolve()
    if output == run_dir or run_dir in output.parents:
        raise ValueError('Output must be outside the processed run')
    output.mkdir(parents=True, exist_ok=False)
    reserve(output, args.min_free_gib)
    fingerprint = (source_path.stat().st_size, source_path.stat().st_mtime_ns)
    settings = dict(source_run=str(run_dir), output=str(output), L=length, G_us=gap_us,H_us=horizon_us,
                    block_minutes=args.block_minutes, min_targets=args.min_targets,
                    phase_seed=args.seed if args.seed is not None else config.get('seed',42),
                    candidate_time_allocation='round-robin train/validation/test equal-width blocks (~1:1:1)',
                    notes=['Descriptive protocol feasibility, not model evaluation',
                           'Minimum target count is a diagnostic threshold, not a sample-size guarantee',
                           'No automatic candidate selection; do not search seeds to maximize heldout coverage',
                           'Cleaned flow index only: rows rejected during raw cleaning are not recoverable here',
                           'Approximate local-naive ordering; within-capture evaluation only'])
    dump(output/'config.json',settings)
    with closing(sqlite3.connect(source_path.as_uri()+'?mode=ro',uri=True)) as src:
        src.execute('PRAGMA query_only=ON')
        info = src.execute('SELECT f.source,s.path,s.hash,min(f.start),max(f.end),max(f.resolution),count(*) FROM flows f JOIN sources s ON s.id=f.source GROUP BY f.source ORDER BY f.source').fetchall()
        total = sum(row[6] for row in info)
        # Source/host/time diagnostics before changing any hypothetical split.
        print('Exporting class/host/time inventory...',flush=True)
        bin_us = args.time_bin_minutes*60*1_000_000
        with (output/'class_host_time.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(['source_id','source_file','capture','destination_host','label','bin_start_local_naive','flows'])
            paths={row[0]:Path(row[1]).name for row in info}
            query='SELECT source,capture,host,y,(end / ?)*? AS bin,count(*) FROM flows GROUP BY source,capture,host,y,bin ORDER BY source,capture,host,bin,y'
            for sid,capture,host,y,bin,n in src.execute(query,(bin_us,bin_us)):
                writer.writerow([sid,paths[sid],capture,host,labels[y],local_time(bin),n])
        class_inventory=src.execute('SELECT source,y,count(*),count(DISTINCT host),min(end),max(end) FROM flows GROUP BY source,y ORDER BY source,y').fetchall()
        with (output/'class_inventory.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f);writer.writerow(['source_id','source_file','label','clean_flows','destination_hosts','first_end_estimate_local','last_end_estimate_local'])
            writer.writerows([sid,paths[sid],labels[y],n,hosts,local_time(low),local_time(high)] for sid,y,n,hosts,low,high in class_inventory)
        print('Calculating unsplit history upper bound...',flush=True)
        query="SELECT source,capture,host,0,end,record,y,'unsplit' FROM flows ORDER BY source,capture,host,end,record"
        upper,short,long=eligibility(src.execute(query),length,gap_us,horizon_us)
        with (output/'unsplit_upper_bound.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f);writer.writerow(['label','eligible_without_split_or_duplicate_purge','insufficient_history','span_above_horizon'])
            writer.writerows([label,upper['unsplit',y],short['unsplit',y],long['unsplit',y]] for y,label in labels.items())
        # Existing index already includes the original split and fingerprint purge.
        query='SELECT source,capture,host,split,end,record,y,split FROM flows WHERE split IS NOT NULL ORDER BY source,capture,host,split,end,record'
        eligible,short,long=eligibility(src.execute(query),length,gap_us,horizon_us)
        support=Counter({(s,y):n for s,y,n in src.execute('SELECT split,y,count(*) FROM flows WHERE split IS NOT NULL GROUP BY split,y')})
        records,summary=summarize('existing',total,support,eligible,short,long,labels,args.min_targets,total-sum(support.values()),None)
        all_records,summaries=records,[summary]
        # The working copy stores only IDs and candidate assignments/fingerprints;
        # metadata stays in the attached read-only source DB. No NumPy required.
        with tempfile.TemporaryDirectory(prefix='work-',dir=output) as temporary:
            with closing(sqlite3.connect((Path(temporary)/'assignments.sqlite').as_uri(),uri=True)) as db:
                db.execute('PRAGMA cache_size=-32768')
                db.execute('PRAGMA temp_store=FILE')
                db.execute('ATTACH DATABASE ? AS raw',(source_path.as_uri()+'?mode=ro',))
                db.executescript('CREATE TABLE assignments(id INTEGER PRIMARY KEY,split TEXT,segment INTEGER,fingerprint BLOB);')
                for minutes in args.block_minutes:
                    reserve(output,args.min_free_gib)
                    name=f'cyclic_{minutes}min'
                    print(f'Checking {name}...',flush=True)
                    db.execute('DELETE FROM assignments')
                    boundaries=[]
                    for sid,path,digest,low,high,resolution,n in info:
                        phase=int.from_bytes(hashlib.sha256(f"{settings['phase_seed']}:{digest}".encode()).digest(),'big')%3
                        intervals=candidate_intervals(low,high,minutes*60*1_000_000,phase)
                        margin=horizon_us+resolution
                        for segment,split,left,right in intervals:
                            # No artificial embargo at the outer source edges.
                            safe_left=left+margin if segment else left-1
                            safe_right=right-margin if segment<len(intervals)-1 else right
                            boundaries.append(dict(candidate=name,source_id=sid,segment=segment,split=split,
                                                   block_start_us=left,block_end_us=right,safe_start_us=safe_left,
                                                   safe_end_us=safe_right,embargo_us=margin,
                                                   empty_after_embargo=safe_left>=safe_right))
                            if safe_left>=safe_right:
                                continue
                            db.execute('''INSERT INTO assignments SELECT id,?,?,fingerprint FROM raw.flows
                                WHERE source=? AND start>? AND end<?''',(split,segment,sid,safe_left,safe_right))
                        reserve(output,args.min_free_gib)
                    assigned=db.execute('SELECT count(*) FROM assignments').fetchone()[0]
                    db.execute('CREATE INDEX IF NOT EXISTS duplicate_check ON assignments(fingerprint,split)')
                    db.execute('''DELETE FROM assignments WHERE fingerprint IN
                        (SELECT fingerprint FROM assignments GROUP BY fingerprint HAVING count(DISTINCT split)>1)''')
                    kept=db.execute('SELECT count(*) FROM assignments').fetchone()[0]
                    db.commit()
                    support=Counter({(s,y):n for s,y,n in db.execute('SELECT a.split,f.y,count(*) FROM assignments a JOIN raw.flows f ON f.id=a.id GROUP BY a.split,f.y')})
                    query='''SELECT f.source,f.capture,f.host,a.segment,f.end,f.record,f.y,a.split
                        FROM assignments a JOIN raw.flows f ON f.id=a.id
                        ORDER BY f.source,f.capture,f.host,a.segment,f.end,f.record'''
                    eligible,short,long=eligibility(db.execute(query),length,gap_us,horizon_us)
                    records,summary=summarize(name,total,support,eligible,short,long,labels,args.min_targets,total-assigned,assigned-kept)
                    summary['empty_blocks_after_embargo']=sum(b['empty_after_embargo'] for b in boundaries)
                    all_records.extend(records);summaries.append(summary)
                    dump(output/f'{name}_boundaries.json',boundaries)
    if fingerprint != (source_path.stat().st_size,source_path.stat().st_mtime_ns):
        raise RuntimeError('Source SQLite changed during inspection')
    with (output/'candidate_support.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(all_records[0]));writer.writeheader();writer.writerows(all_records)
    impossible=[label for y,label in labels.items() if not upper['unsplit',y]]
    result=dict(settings=settings,candidates=summaries,classes_without_any_unsplit_windows=impossible,
                recommendation='No automatic protocol selection. Review support and assumptions before locking a split.',
                source_size_mtime_unchanged=True,elapsed_seconds=round(time.monotonic()-started,2))
    dump(output/'report.json',result)
    lines=['# Split feasibility', '',f'Source run: `{run_dir}`', '',
           f'L={length}, G={gap_us/1e6:g}s, H={horizon_us/1e6:g}s; minimum {args.min_targets} eligible targets/class/split.', '',
           'Support is before sample budget selection. Counts do not guarantee independent events or reliable model metrics.', '',
           '| Candidate | Classes train/validation/test | All classes meet minimum | Closed-set observed |',
           '|---|---|---|---|']
    for s in summaries:
        represented='/'.join(str(s['represented_classes'][split]) for split in SPLITS)
        lines.append(f"| {s['candidate']} | {represented} | {s['all_classes_min_support_gate']} | {s['closed_set_observed_gate']} |")
    lines += ['', 'Candidate blocks rotate train/validation/test (~1:1:1 time allocation); this differs from existing 70/15/15 time holdout. '
              'Source phase is fixed by hash/seed, never by labels. No search over phase or model scores is performed.', '',
              'Embargo is H + source timestamp resolution on both sides of every internal transition. '
              'Blocks shorter than twice this margin can become empty. History resets at every block boundary; '
              'fingerprints crossing splits are removed from every affected split.', '',
              'Existing null assignments combine original purge and duplicate exclusions; their separate reasons are not recoverable from this index. '
              'New candidates are recomputed from all cleaned flows, including those with an existing null split.', '',
              f'Classes with no unsplit eligible windows under the current L/G/H: {impossible or "none"}. '
              'The unsplit diagnostic ignores split and cross-split duplicate removal and is an optimistic history bound, not a valid evaluation split.', '',
              'See candidate_support.csv for missing/weak classes, class_inventory.csv and class_host_time.csv for temporal/host context. '
              'This command does not select a final protocol, alter the source run, export model features, or train models.', '']
    (output/'report.md').write_text('\n'.join(lines),encoding='utf-8')
    (output/'COMPLETED').write_text('Feasibility analysis finished; this is not a processed training run.\n',encoding='utf-8')
    print(f'Report: {output}',flush=True)
    return output


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,required=True)
    parser.add_argument('--sequence-length',type=int,
                        help='Hypothetical window length for feasibility only; source run is unchanged.')
    parser.add_argument('--output-dir',type=Path)
    parser.add_argument('--block-minutes',type=int,nargs='+',default=[30,60])
    parser.add_argument('--time-bin-minutes',type=int,default=5)
    parser.add_argument('--min-targets',type=int,default=20)
    parser.add_argument('--min-free-gib',type=float,default=1)
    parser.add_argument('--seed',type=int,help='Default: existing run seed. Do not search seeds for heldout coverage.')
    args=parser.parse_args(argv)
    if args.sequence_length is not None and args.sequence_length < 2:
        parser.error('--sequence-length must be at least 2')
    if min(args.block_minutes)<=0 or args.time_bin_minutes<=0 or args.min_targets<=0 or not 0<=args.min_free_gib<float('inf'):
        parser.error('Block/time bin/min-targets must be positive; free-space reserve must be finite and nonnegative')
    args.block_minutes=list(dict.fromkeys(args.block_minutes))
    try:
        run(args)
    except (OSError,ValueError,KeyError,sqlite3.Error) as exc:
        parser.exit(1,f'Feasibility failed: {exc}\n')


if __name__=='__main__':
    main()
