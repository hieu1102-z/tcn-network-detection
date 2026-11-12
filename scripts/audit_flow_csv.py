"""Read-only full CSV audit; Python standard library only.

Run from any directory: python scripts/audit_flow_csv.py
Rows means CSV records excluding the header (quoted multiline fields count once).
"""

import argparse
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
TIME = re.compile(
    r"^(?P<date>\d{1,4}[-/]\d{1,2}[-/]\d{1,4})[ T]"
    r"(?P<hour>\d{1,2}):(?P<minute>\d{2})"
    r"(?::(?P<second>\d{2})(?:\.(?P<fraction>\d{1,6}))?)?"
    r"(?:\s*(?P<ampm>AM|PM))?$", re.IGNORECASE,
)


@lru_cache(maxsize=65536)
def parse_time(value):
    """Explicit D/M/Y or ISO date; no timezone or PM correction is inferred."""
    match = TIME.fullmatch(value)
    if not match:
        return None
    g = match.groupdict()
    try:
        date = g['date']
        if '-' in date:
            year, month, day = map(int, date.split('-'))
            if len(date.split('-')[0]) != 4:
                return None
        else:
            day, month, year = map(int, date.split('/'))
            if len(date.split('/')[-1]) != 4:
                return None
        hour = int(g['hour'])
        if g['ampm']:
            if not 1 <= hour <= 12:
                return None
            hour = hour % 12 + (12 if g['ampm'].upper() == 'PM' else 0)
        fraction = g['fraction'] or ''
        dt = datetime(year, month, day, hour, int(g['minute']),
                      int(g['second'] or 0), int(fraction.ljust(6, '0') or 0))
        precision = (f"fraction_{len(fraction)}_digits" if fraction else
                     'second' if g['second'] is not None else 'minute')
        ambiguous = not g['ampm'] and '/' in date and 1 <= int(g['hour']) <= 12
        return dt, precision, ambiguous
    except ValueError:
        return None


def scan(path, dataset, encoding, large_us, progress_every):
    start = time.monotonic()
    before = path.stat()
    counts = Counter()
    labels, dates, hours, precision, examples = (Counter() for _ in range(5))
    bad_examples = []
    duration_min = duration_max = None
    time_min = time_max = previous = None
    with path.open('r', encoding=encoding, newline='') as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader)
        header = [name.strip() for name in header]
        required = ('Label', 'Timestamp', 'Flow Duration')
        for name in required:
            if header.count(name) != 1:
                raise ValueError(f'{path}: expected exactly one {name!r} column')
        li, ti, di = (header.index(name) for name in required)
        for row in reader:
            counts['records'] += 1
            if progress_every and counts['records'] % progress_every == 0:
                print(f'  {path.name}: {counts["records"]:,} records', flush=True)
            if not row or all(not value.strip() for value in row):
                counts['empty_records'] += 1
                continue
            if len(row) != len(header):
                counts['malformed_width'] += 1
                if len(bad_examples) < 5:
                    bad_examples.append({'record': counts['records'], 'columns': len(row)})
                continue
            counts['data_records'] += 1
            label, raw_time, raw_duration = (row[i].strip() for i in (li, ti, di))
            labels[label] += 1
            if not label:
                counts['missing_label'] += 1
            parsed = parse_time(raw_time)
            if parsed is None:
                counts['timestamp_invalid' if raw_time else 'timestamp_missing'] += 1
                if len(examples) < 10 or raw_time in examples:
                    examples[raw_time] += 1
            else:
                dt, resolution, ambiguous = parsed
                counts['timestamp_parsed'] += 1
                counts['timestamp_12h_ambiguous'] += int(ambiguous)
                precision[resolution] += 1
                dates[dt.date().isoformat()] += 1
                hours[dt.strftime('%Y-%m-%d %H:00')] += 1
                time_min = dt if time_min is None else min(time_min, dt)
                time_max = dt if time_max is None else max(time_max, dt)
                if previous is not None:
                    counts['adjacent_time_equal'] += int(dt == previous)
                    counts['adjacent_time_backwards'] += int(dt < previous)
                previous = dt
            if not raw_duration:
                counts['duration_missing'] += 1
                continue
            try:
                duration = Decimal(raw_duration)
            except InvalidOperation:
                counts['duration_invalid_numeric'] += 1
                continue
            if not duration.is_finite():
                counts['duration_nonfinite'] += 1
                continue
            counts['duration_finite'] += 1
            counts['duration_negative'] += int(duration < 0)
            counts['duration_zero'] += int(duration == 0)
            counts['duration_fractional_us'] += int(duration != duration.to_integral_value())
            counts['duration_above_review_threshold'] += int(duration > large_us)
            duration_min = duration if duration_min is None else min(duration_min, duration)
            duration_max = duration if duration_max is None else max(duration_max, duration)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise RuntimeError(f'Source changed during audit: {path}')
    assert counts['records'] == sum(counts[k] for k in ('empty_records', 'malformed_width', 'data_records'))
    assert sum(labels.values()) == counts['data_records']
    assert sum(counts[k] for k in ('timestamp_parsed', 'timestamp_invalid', 'timestamp_missing')) == counts['data_records']
    assert sum(counts[k] for k in ('duration_finite', 'duration_missing', 'duration_invalid_numeric', 'duration_nonfinite')) == counts['data_records']
    # Explicit zero keys keep JSON schema consistent across files.
    for key in ('records empty_records malformed_width data_records missing_label timestamp_parsed '
                'timestamp_invalid timestamp_missing timestamp_12h_ambiguous adjacent_time_equal '
                'adjacent_time_backwards duration_missing duration_invalid_numeric duration_nonfinite '
                'duration_finite duration_negative duration_zero duration_fractional_us '
                'duration_above_review_threshold').split():
        counts.setdefault(key, 0)
    return dict(dataset=dataset, file=path.name, path=str(path.resolve()), bytes=before.st_size,
                mtime_ns=before.st_mtime_ns, columns=len(header), counts=dict(counts),
                labels=dict(sorted(labels.items())), dates=dict(sorted(dates.items())),
                hour_counts=dict(sorted(hours.items())), timestamp_text_precision=dict(precision),
                timestamp_min=time_min.isoformat(' ') if time_min else None,
                timestamp_max=time_max.isoformat(' ') if time_max else None,
                duration_min_us=str(duration_min) if duration_min is not None else None,
                duration_max_us=str(duration_max) if duration_max is not None else None,
                invalid_timestamp_examples=dict(examples), malformed_examples=bad_examples,
                elapsed_seconds=round(time.monotonic() - start, 2))


def write_report(output, results, errors, settings):
    output.mkdir(parents=True, exist_ok=True)
    payload = dict(generated_at=datetime.now().astimezone().isoformat(),
                   settings=settings, files=results, errors=errors,
                   complete=not errors)
    (output / 'audit.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    lines = ['# Kiểm tra toàn bộ CSV flow', '',
             f"Trạng thái: {'HOÀN TẤT' if not errors else 'CHƯA ĐẦY ĐỦ — có lỗi đọc file'}.", '',
             'Đây là EDA chất lượng dữ liệu để quyết định preprocess. Không sửa raw.', '',
             'Số dòng là số record CSV, không tính header; dòng trống và record sai số cột được đếm riêng. '
             'Thống kê nhãn/thời gian/duration chỉ áp dụng record không trống và đúng số cột.', '',
             'Timestamp dùng D/M/Y hoặc ISO, giữ giờ raw, không suy đoán PM hay UTC. '
             'Parse thành công không chứng minh giờ đúng. Độ phân giải là độ chi tiết chữ trong CSV, '
             'không chứng minh độ chính xác đồng hồ. Giờ D/M/Y từ 1–12 thiếu AM/PM được đánh dấu có thể mơ hồ.', '',
             'Duration giả định đơn vị microsecond theo schema flow. Số âm, thiếu, không hữu hạn và '
             'không phải số cần xử lý; số 0 và vượt ngưỡng chỉ là mục cần xem xét, chưa tự kết luận lỗi. '
             f"Ngưỡng xem xét: {settings['duration_review_us']} µs.", '',
             'Adjacent ties/backwards so sánh các timestamp parse được liên tiếp trong thứ tự CSV; '
             'không đo tất cả trùng lặp toàn file và không khẳng định CSV vốn đã sắp xếp.', '']
    for dataset in settings['datasets']:
        subset = [r for r in results if r['dataset'] == dataset]
        totals = Counter()
        for r in subset:
            totals.update(r['counts'])
        lines += [f'## {dataset}', '', f"File đọc thành công: {len(subset)}; record: {totals['records']:,}; "
                  f"data record: {totals['data_records']:,}; trống: {totals['empty_records']:,}.", '']
        for r in subset:
            c = r['counts']
            lines += [f"### {r['file']}", '',
                      f"- Record: {c['records']:,}; data: {c['data_records']:,}; trống: {c['empty_records']:,}; sai số cột: {c['malformed_width']:,}.",
                      f"- Timestamp parse được: {c['timestamp_parsed']:,}; thiếu: {c['timestamp_missing']:,}; không parse được: {c['timestamp_invalid']:,}; có thể mơ hồ 12h: {c['timestamp_12h_ambiguous']:,}.",
                      f"- Khoảng raw: `{r['timestamp_min']}` → `{r['timestamp_max']}`.",
                      f"- Độ chi tiết timestamp: {json.dumps(r['timestamp_text_precision'], ensure_ascii=False)}.",
                      f"- Duration min/max (µs): {r['duration_min_us']} / {r['duration_max_us']}.",
                      '- Duration: ' + '; '.join(f'{k}={c[k]:,}' for k in c if k.startswith('duration_') and k != 'duration_finite') + '.',
                      f"- Timestamp liền kề bằng nhau: {c['adjacent_time_equal']:,}; đi lùi: {c['adjacent_time_backwards']:,}.", '',
                      '| Nhãn (đã strip khoảng trắng) | Số dòng |', '|---|---:|']
            lines += [f"| {label.replace('|', '/')} | {count:,} |" for label, count in r['labels'].items()]
            lines += ['', '| Giờ raw theo ngày | Số dòng |', '|---|---:|']
            lines += [f'| {hour} | {count:,} |' for hour, count in r['hour_counts'].items()]
            lines += ['']
    if errors:
        lines += ['## Lỗi đọc file', '', '```json', json.dumps(errors, ensure_ascii=False, indent=2), '```']
    (output / 'audit.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-root', type=Path, default=ROOT / 'data/raw')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'private/note' / ('flow-csv-audit-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f')))
    parser.add_argument('--datasets', nargs='+', choices=['cicids2017', 'cicddos2019'], default=['cicids2017', 'cicddos2019'])
    parser.add_argument('--encoding', default='utf-8-sig', help='Strict decoding; change explicitly if source encoding differs')
    parser.add_argument('--duration-review-us', type=int, default=120_000_000)
    parser.add_argument('--progress-every', type=int, default=1_000_000)
    args = parser.parse_args()
    if args.duration_review_us <= 0 or args.progress_every < 0:
        parser.error('duration threshold must be positive; progress interval must be nonnegative')
    settings = dict(datasets=args.datasets, raw_root=str(args.raw_root.resolve()),
                    encoding=args.encoding, duration_review_us=args.duration_review_us)
    results, errors = [], []
    for dataset in args.datasets:
        files = sorted((args.raw_root / dataset).rglob('*.csv'))
        if not files:
            errors.append(dict(dataset=dataset, error='No CSV files found'))
        for path in files:
            print(f'Scanning {dataset}/{path.name}', flush=True)
            try:
                results.append(scan(path, dataset, args.encoding, Decimal(args.duration_review_us), args.progress_every))
                print(f"  Done: {results[-1]['counts']['records']:,} records", flush=True)
            except (OSError, UnicodeError, csv.Error, ValueError, RuntimeError, StopIteration) as exc:
                errors.append(dict(dataset=dataset, path=str(path.resolve()), error=f'{type(exc).__name__}: {exc}'))
                print(f'  ERROR: {exc}', file=sys.stderr, flush=True)
            write_report(args.output_dir, results, errors, settings)
    write_report(args.output_dir, results, errors, settings)
    print(f'Report: {args.output_dir.resolve()}', flush=True)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
