"""Inspect an explicit flow-sequence or historical tabular processed run.

Examples:
  python src/show_processed.py --run-dir PATH --summary-only
  python src/show_processed.py --run-dir PATH --split train --head 3 --show-window
"""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import json
import csv
import pickle
import sqlite3
from pathlib import Path
import sys

import pandas as pd
import numpy as np

if __package__:
    from .preprocessing import iter_processed_batches
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from src.preprocessing import iter_processed_batches


def show_table(frame):
    print(frame.to_string(index=False, max_colwidth=45) if not frame.empty else '(no rows)')


def show_benchmark(args):
    from src.preprocessing.benchmark_200k import iter_benchmark_batches
    root = args.data_dir
    config = json.loads((root / 'run_config.json').read_text(encoding='utf-8'))
    print(f"Dataset: {config['dataset']} | benchmark-200k | within-capture group split")
    print(f"L={config['sequence_length']} | block={config['block_size']} | padding + explicit mask")
    for name in ('data_gate.json', 'row_cleaning.json'):
        path = root / 'reports' / name
        if path.exists():
            print(name, path.read_text(encoding='utf-8'))
    for name in ('sampling_summary.csv', 'split_support.csv', 'history_coverage.csv'):
        path = root / 'reports' / name
        if path.exists():
            print(f'\n{name}')
            show_table(pd.read_csv(path))
    if args.summary_only:
        return
    names = json.loads((root / 'feature_schema.json').read_text(encoding='utf-8'))['features']
    chosen = args.features or names[:args.max_columns]
    if set(chosen)-set(names):
        raise ValueError('Unknown feature requested')
    indices = [names.index(n) for n in chosen]
    target_id = None
    if args.window_id is not None:
        with closing(sqlite3.connect((root/'manifest.sqlite').as_uri()+'?mode=ro', uri=True)) as db:
            row = db.execute('SELECT s.hash,f.record FROM windows w JOIN flows f ON f.id=w.target JOIN sources s ON s.id=f.source WHERE w.id=?', (args.window_id,)).fetchone()
        if row is None:
            raise ValueError('Unknown window ID')
        target_id = f'{row[0]}:{row[1]}'
    splits = ('train','validation','test') if args.split == 'all' else (args.split,)
    for split in splits:
        shown = 0
        batches = iter_benchmark_batches(root, split, scaled=args.scaled, allow_pilot=True, batch_size=min(args.batch_size,128))
        try:
            for x,mask,y,ids in batches:
                for i,row_id in enumerate(ids):
                    if target_id and row_id != target_id:
                        continue
                    if not target_id and shown >= args.head:
                        break
                    print(f'\n{split}: target={row_id}, y={y[i]}, valid_length={int(mask[i].sum())}')
                    if args.show_window or target_id:
                        table=pd.DataFrame(x[i,indices,:].T,columns=chosen)
                        table.insert(0,'valid',mask[i])
                    else:
                        table=pd.DataFrame([x[i,indices,-1]],columns=chosen)
                    show_table(table)
                    shown += 1
                if shown and target_id or not target_id and shown >= args.head:
                    break
        finally:
            batches.close()


def show_flow(args):
    root = args.data_dir
    config = json.loads((root / 'run_config.json').read_text(encoding='utf-8'))
    schema_path = root / 'feature_schema.json'
    schema = json.loads(schema_path.read_text(encoding='utf-8')) if schema_path.exists() else {}
    mapping_path = root / 'label_mapping.json'
    if mapping_path.exists():
        mapping = json.loads(mapping_path.read_text(encoding='utf-8'))['label_to_id']
        labels = {int(y): name for name, y in mapping.items()}
    else:
        # Feasibility failures have support but no fitted transformer/mapping.
        support = pd.read_csv(root / 'split_support.csv')
        labels = dict(enumerate(support['label'].drop_duplicates().tolist()))
    splits = ('train', 'validation', 'test') if args.split == 'all' else (args.split,)
    print(f"Dataset: {config.get('dataset', '?')} | flow-sequence")
    print(f"L={config.get('sequence_length', '?')} | G={config.get('session_gap_seconds', '?')} s | H={config.get('horizon_seconds', '?')} s")
    print(f"Features: {len(schema.get('features', []))} | ordering: {config.get('ordering_quality', 'approximate')}")
    print(f"Sampling: {config.get('selection_policy', 'legacy host-first')}")
    with closing(sqlite3.connect((root / 'windows_manifest.sqlite').as_uri() + '?mode=ro', uri=True)) as db:
        summary, support = [], []
        for split in splits:
            windows = db.execute('SELECT count(*) FROM windows WHERE split=?', (split,)).fetchone()[0]
            flows = db.execute('SELECT count(*) FROM selected WHERE split=?', (split,)).fetchone()[0]
            hosts = db.execute('SELECT count(DISTINCT f.host) FROM selected s JOIN flows f ON f.id=s.flow WHERE s.split=?', (split,)).fetchone()[0]
            summary.append([split, windows, flows, hosts])
            counts = dict(db.execute('SELECT y,count(*) FROM windows WHERE split=? GROUP BY y', (split,)))
            support.extend([split, labels.get(y, str(y)), counts.get(y, 0)] for y in sorted(set(labels) | set(counts)))
        print('\nFull-run summary: windows are samples; stored flows include history.')
        show_table(pd.DataFrame(summary, columns=['split', 'target_windows', 'stored_flows', 'destination_hosts']))
        print('\nTarget label counts:')
        show_table(pd.DataFrame(support, columns=['split', 'label', 'target_windows']))
        coverage_path = root / 'selection_coverage.csv'
        if coverage_path.exists():
            print('\nCoverage before/after selection:')
            coverage = pd.read_csv(coverage_path)
            show_table(coverage.loc[coverage['split'].isin(splits)])
        if args.summary_only:
            return
        if not any((root / marker).exists() for marker in ('COMPLETED', 'PILOT_COMPLETED')):
            raise ValueError('Incomplete run: summary shown, but features cannot be previewed.')
        names = schema['features']
        chosen = args.features or names[:args.max_columns]
        if set(chosen) - set(names):
            raise ValueError(f'Unknown feature names: {set(chosen) - set(names)}')
        indices = [names.index(name) for name in chosen]
        print(f"\nPreview: {'scaled' if args.scaled else 'unscaled'}; {len(chosen)}/{len(names)} feature columns.")
        print(f'Full schema: {schema_path}')
        with (root / 'shards.csv').open(encoding='utf-8', newline='') as f:
            shards = {int(r['shard_id']): r['features'] for r in csv.DictReader(f)}
        processor = None
        if args.scaled:
            with (root / 'preprocessor.pkl').open('rb') as f:
                processor = pickle.load(f)

        def read_window(blob, split):
            result = []
            for fid in np.frombuffer(blob, dtype='<i8'):
                meta = db.execute('''SELECT s.shard,s.local_row,f.end,f.y,so.hash,f.record,f.host
                    FROM selected s JOIN flows f ON f.id=s.flow JOIN sources so ON so.id=f.source
                    WHERE s.flow=? AND s.split=?''', (int(fid), split)).fetchone()
                if meta is None:
                    raise ValueError(f'Flow {fid} missing or crossing split')
                array = np.load(root / shards[meta[0]], mmap_mode='r', allow_pickle=False)
                try:
                    vector = np.array(array[meta[1]], copy=True)
                finally:
                    array._mmap.close()
                if processor is not None:
                    vector = processor.scaled(vector.reshape(1, -1))[0]
                if not np.isfinite(vector).all():
                    raise ValueError('Nonfinite features')
                result.append((int(fid), meta, vector))
            return result

        found = False
        for split in splits:
            if args.window_id is not None:
                windows = db.execute('SELECT id,y,target,span,history FROM windows WHERE split=? AND id=?', (split, args.window_id)).fetchall()
            else:
                head = min(args.head, args.limit) if args.limit else args.head
                windows = db.execute('SELECT id,y,target,span,history FROM windows WHERE split=? ORDER BY id LIMIT ?', (split, head)).fetchall()
            if not windows:
                continue
            found = True
            print(f'\n{split}: first {len(windows)} requested windows (feature values of target flow)')
            preview = []
            for wid, y, target, span, blob in windows:
                sequence = read_window(blob, split)
                fid, meta, vector = sequence[-1]
                if fid != target:
                    raise ValueError('Target differs from final flow')
                row = dict(window_id=wid, label=labels.get(y, str(y)), L=len(sequence), span_s=span / 1e6,
                           destination_host=meta[6], target_row_id=f'{meta[4]}:{meta[5]}')
                row.update(zip(chosen, vector[indices]))
                preview.append(row)
            show_table(pd.DataFrame(preview))
            if args.show_window or args.window_id is not None:
                wid, y, target, span, blob = windows[0]
                sequence = read_window(blob, split)
                print(f'\nWindow {wid}: all timesteps; final flow is the target.')
                print(f'Sequence shape [F,L]: ({len(names)}, {len(sequence)})')
                print(f'Target row_id: {sequence[-1][1][4]}:{sequence[-1][1][5]}')
                steps = []
                for step, (fid, meta, vector) in enumerate(sequence):
                    row = dict(step=step, flow_id=fid, end_estimate_us=meta[2],
                               flow_label=labels.get(meta[3], str(meta[3])), target=fid == target)
                    row.update(zip(chosen, vector[indices]))
                    steps.append(row)
                show_table(pd.DataFrame(steps))
        if args.window_id is not None and not found:
            raise ValueError('Window ID not found in selected split(s)')


def show_tabular(args):
    if args.show_window or args.window_id is not None:
        raise ValueError('Window options require a flow-sequence run')
    schema = json.loads((args.data_dir / 'feature_schema.json').read_text(encoding='utf-8'))
    chosen = args.features or schema['features'][:args.max_columns]
    if set(chosen) - set(schema['features']):
        raise ValueError('Unknown feature name')
    for split in ('train', 'validation', 'test') if args.split == 'all' else (args.split,):
        counts, rows, preview = Counter(), 0, []
        with closing(iter_processed_batches(args.data_dir, split, args.batch_size, args.scaled)) as batches:
            for features, metadata in batches:
                size = min(len(features), args.limit - rows) if args.limit is not None else len(features)
                metadata = metadata.iloc[:size]
                counts.update(metadata['label'])
                if rows < args.head and not args.summary_only:
                    take = min(size, args.head - rows)
                    sample = pd.DataFrame(features[:take], columns=schema['features'])[chosen]
                    sample.insert(0, 'label', metadata.label.iloc[:take].to_numpy())
                    sample.insert(0, 'row_id', metadata.row_id.iloc[:take].to_numpy())
                    preview.append(sample)
                rows += size
                if args.limit is not None and rows >= args.limit:
                    break
        print(f"Split: {split}\nRows inspected: {rows:,}\nFeatures: {len(schema['features'])}")
        print(f'Label counts in inspected scope: {dict(sorted(counts.items()))}')
        if preview:
            show_table(pd.concat(preview, ignore_index=True))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", "--run-dir", dest="data_dir", type=Path, required=True, help="Explicit processed run directory.")
    parser.add_argument("--split", choices=("all", "train", "validation", "test"), default="all")
    parser.add_argument("--head", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=4096)
    parser.add_argument("--limit", type=int, help="Tabular: rows inspected per split. Flow-sequence: preview cap; summary always covers full run.")
    parser.add_argument("--scaled", action="store_true")
    parser.add_argument('--summary-only', action='store_true', help='Counts and coverage only; no feature reads for flow-sequence.')
    parser.add_argument('--max-columns', type=int, default=8)
    parser.add_argument('--features', nargs='+', help='Exact feature names to display; quote names with spaces.')
    parser.add_argument('--show-window', action='store_true', help='Display all timesteps of the first preview window per split.')
    parser.add_argument('--window-id', type=int, help='Inspect a specific window, including all timesteps.')
    args = parser.parse_args(argv)
    if args.head < 0 or args.max_columns <= 0 or args.batch_size <= 0 or (args.limit is not None and args.limit <= 0):
        parser.error("--head must be nonnegative; --batch-size and --limit must be positive.")
    if args.window_id is not None and (args.window_id <= 0 or args.summary_only):
        parser.error('--window-id must be positive and cannot be combined with --summary-only')
    args.data_dir = args.data_dir.resolve()
    if not args.data_dir.is_dir():
        parser.error(f'Run directory does not exist: {args.data_dir}')
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='replace')
    print(f'Run: {args.data_dir}')
    status = next((name for name in ('FAILED.json', 'OFFLINE_COMPLETED', 'COMPLETED', 'PILOT_COMPLETED') if (args.data_dir / name).exists()), 'INCOMPLETE')
    print(f'Status: {status}')
    readiness = args.data_dir / 'reports/readiness.json'
    if readiness.exists():
        print(readiness.read_text(encoding='utf-8'))
    if (args.data_dir / 'ESTIMATE_ONLY').exists():
        print('Disk estimate only; no raw scan, features or trainable benchmark.')
        print((args.data_dir/'reports/disk_preflight.json').read_text(encoding='utf-8'))
        return
    if status == 'PILOT_COMPLETED':
        print('Pilot output: inspect class coverage before training.')
    try:
        if (args.data_dir / 'manifest.sqlite').exists() and json.loads((args.data_dir/'run_config.json').read_text(encoding='utf-8')).get('method') in ('within-capture-block-component-200k-v1', 'within-capture-block-component-200k-v2'):
            show_benchmark(args)
        elif (args.data_dir / 'windows_manifest.sqlite').exists():
            show_flow(args)
        else:
            show_tabular(args)
    except (OSError, ValueError, KeyError, sqlite3.Error) as exc:
        parser.exit(1, f'Inspection failed: {exc}\n')


if __name__ == "__main__":
    main()
