"""Streaming label quality and bounded, reproducible stratified EDA samples."""
from collections import Counter

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


class LabelAnalysis:
    def __init__(self, seed, per_label):
        self.rng = np.random.default_rng(seed)
        self.limit = per_label
        self.counts = Counter()
        self.quality = Counter()
        self.samples = {}
        self.keys = {}
        self.numeric = set()
        self.text = set()
        self.bounds = {}

    def update(self, raw):
        labels = raw['Label'].astype('string').str.strip().replace('', pd.NA).fillna('<MISSING>')
        numbers = {}
        for col in raw.columns:
            if col == 'Label' or col.lower().startswith('unnamed:'):
                continue
            v = pd.to_numeric(raw[col], errors='coerce').astype(float)
            if (raw[col].notna() & v.isna()).any():
                self.text.add(col)
            if v.notna().any():
                self.numeric.add(col)
            numbers[col] = v
            finite = v[np.isfinite(v)]
            if len(finite):
                low, high = self.bounds.get(col, (np.inf, -np.inf))
                self.bounds[col] = (min(low, finite.min()), max(high, finite.max()))
        numeric = pd.DataFrame(numbers, index=raw.index)
        for label, indices in labels.groupby(labels, sort=False).groups.items():
            group = numeric.loc[indices]
            self.counts[label] += len(group)
            for col in group:
                v = group[col]
                metrics = {
                    'missing_count': int(raw.loc[indices, col].isna().sum()),
                    'parse_failure_count': int((raw.loc[indices, col].notna() & v.isna()).sum()),
                    'inf_count': int(np.isinf(v).sum()),
                    'negative_count': int((v.lt(0) & np.isfinite(v)).sum()),
                    'finite_count': int(np.isfinite(v).sum()),
                }
                for metric, count in metrics.items():
                    self.quality[label, col, metric] += count
            # Uniform random priorities within each label, independent of chunk boundaries.
            keys = self.rng.random(len(group))
            if len(group) > self.limit:
                take = np.argpartition(keys, self.limit - 1)[:self.limit]
                group, keys = group.iloc[take], keys[take]
            previous = self.samples.get(label, group.iloc[:0])
            combined = pd.concat([previous, group], ignore_index=True)
            keys = np.concatenate([self.keys.get(label, np.array([])), keys])
            take = np.argsort(keys)[:self.limit]
            self.samples[label] = combined.iloc[take].reset_index(drop=True)
            self.keys[label] = keys[take]

    def write(self, target, preferred, uniform, duplicates):
        tables, figures = target / 'tables', target / 'figures'
        columns = sorted(self.numeric - self.text)
        quality, stats, support = [], [], []
        uniform_counts = uniform['Label'].astype('string').str.strip().replace('', pd.NA).fillna('<MISSING>').value_counts()
        for label, count in self.counts.items():
            sample = self.samples[label]
            support.append(dict(label=label, scanned_rows=count,
                                uniform_sample_rows=int(uniform_counts.get(label, 0)),
                                stratified_sample_rows=len(sample),
                                sampling_fraction=len(sample) / count,
                                low_support=len(sample) < 30))
            for col in columns:
                row = dict(label=label, feature=col, rows=count, scope='all_scanned_rows')
                for metric in ('missing_count', 'parse_failure_count', 'inf_count', 'negative_count', 'finite_count'):
                    row[metric] = self.quality[label, col, metric]
                row['missing_pct'] = row['missing_count'] / count * 100
                quality.append(row)
                v = sample[col].replace([np.inf, -np.inf], np.nan).dropna()
                q = v.quantile([.25, .5, .75, .95])
                stats.append(dict(label=label, feature=col, sample_rows=len(sample),
                                  finite_sample_count=len(v), p25=q.loc[.25], median=q.loc[.5],
                                  p75=q.loc[.75], p95=q.loc[.95], scope='stratified_sample'))
        quality = pd.DataFrame(quality)
        stats = pd.DataFrame(stats, columns=['label', 'feature', 'sample_rows', 'finite_sample_count',
                                             'p25', 'median', 'p75', 'p95', 'scope'])
        support = pd.DataFrame(support)
        for name, frame in [('label_quality', quality), ('feature_stats_by_label', stats), ('sample_support', support)]:
            frame.to_csv(tables / f'{name}.csv', index=False, encoding='utf-8-sig')
        parts = ['## 7. Phân tích theo nhãn và nhận xét',
                 f'Mẫu phân tầng ngẫu nhiên tối đa {self.limit:,} dòng/nhãn; seed riêng, không thay thế mẫu tổng quan. '
                 'Tỷ lệ lớp và bảng chất lượng dùng mọi dòng đã quét; phân vị và biểu đồ dùng mẫu phân tầng. '
                 'Không suy tỷ lệ lớp tự nhiên từ biểu đồ này. <MISSING> được giữ riêng, không coi là ATTACK.',
                 '[Chất lượng theo nhãn](tables/label_quality.csv) | [Phân vị theo nhãn](tables/feature_stats_by_label.csv) | [Số mẫu từng lớp](tables/sample_support.csv)']
        counts = pd.Series(self.counts).sort_values(ascending=False)
        parts.append(f'Lớp lớn nhất: {counts.index[0]} ({counts.iloc[0]:,} dòng, {counts.iloc[0]/counts.sum()*100:.4f}%). '
                     f'Lớp nhỏ nhất: {counts.index[-1]} ({counts.iloc[-1]:,} dòng).')
        rare = support.loc[support.low_support, 'label'].tolist()
        parts.append('Lớp có dưới 30 dòng trong mẫu phân tầng (ngưỡng cảnh báo mô tả, không phải bảo đảm thống kê): '
                     + (', '.join(rare) if rare else 'không có') + '.')
        traffic_groups = {('BENIGN' if label.upper() == 'BENIGN' else 'ATTACK')
                          for label in self.counts if label != '<MISSING>'}
        if len(traffic_groups) < 2:
            parts.append('**Chưa đủ hai nhóm BENIGN và ATTACK trong phần dữ liệu đã đọc để so sánh nhị phân.** '
                         'Đặc biệt, lấy các dòng đầu mỗi file có thể bỏ sót hoàn toàn tấn công; cần quét toàn bộ.')
        features = [c for c in preferred if c in columns][:8]
        frames = [frame[columns].assign(Label=label) for label, frame in self.samples.items()]
        plot = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
        for i, col in enumerate(features):
            data = plot[['Label', col]].replace([np.inf, -np.inf], np.nan).dropna()
            data = data[data.Label.ne('<MISSING>')].copy()
            if data.empty:
                continue
            data['Traffic'] = np.where(data.Label.str.upper().eq('BENIGN'), 'BENIGN', 'ATTACK')
            fig, axes = plt.subplots(1, 3, figsize=(19, 6))
            sns.boxplot(data=data, x='Traffic', y=col, showfliers=False, ax=axes[0])
            sns.boxplot(data=data, x='Label', y=col, showfliers=False, ax=axes[1])
            for ax in axes[:2]:
                ax.set_yscale('symlog', linthresh=1)
                ax.tick_params(axis='x', rotation=90)
            axes[0].set_title('BENIGN / ATTACK (stratified mixture)')
            axes[1].set_title('Original labels; fliers hidden, rows retained')
            transformed = data.assign(signed_log=np.sign(data[col]) * np.log1p(data[col].abs()))
            sns.histplot(data=transformed, x='signed_log', hue='Traffic', stat='density',
                         common_norm=False, element='step', bins=40, ax=axes[2])
            axes[2].set_title('Within-group density (stratified sample)')
            axes[2].set_xlabel('sign(x) * log1p(abs(x)); visualization only')
            fig.tight_layout()
            name = f'by_label_{i+1}.png'
            fig.savefig(figures / name, dpi=110, bbox_inches='tight')
            plt.close(fig)
            parts.append(f'![{col}; symlog](figures/{name})')
            rows = stats[(stats.feature == col) & stats.label.ne('<MISSING>')].dropna(subset=['median'])
            if len(rows) == 1:
                row = rows.iloc[0]
                parts.append(f'**{col}:** chỉ có {row.label} với giá trị hữu hạn trong mẫu; '
                             f'median = {row["median"]:.4g}. Chưa đủ dữ liệu để so sánh giữa các lớp.')
            elif len(rows) > 1:
                low, high = rows.loc[rows['median'].idxmin()], rows.loc[rows['median'].idxmax()]
                parts.append(f'**{col}:** median trên mẫu từ {low["median"]:.4g} ({low.label}) '
                             f'đến {high["median"]:.4g} ({high.label}). '
                             'So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. '
                             'ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.')
        decisions = ['# Quyết định chất lượng dữ liệu', '',
                     'Đây là đề xuất kiểm tra; chưa lọc dòng, sửa nhãn hoặc fit transformer.', '',
                     '| Vấn đề | Bằng chứng / số lượng | Quyết định |', '|---|---|---|']
        if len(quality):
            for metric, action in [('missing_count', 'Chọn imputation trên train; không fit từ toàn dataset.'),
                                   ('inf_count', 'Đổi inf thành NaN khi tiền xử lý; đối soát số ô ảnh hưởng.'),
                                   ('negative_count', 'Kiểm tra miền và sentinel từng cột; chưa xóa giá trị âm.')]:
                subset = quality[quality[metric] > 0]
                decisions.append(f'| {metric} | {subset[metric].sum():,} ô; {subset.feature.nunique()} cột | {action} |')
        constants = [c for c in columns if self.bounds.get(c, (None, None))[0] is not None
                     and self.bounds[c][0] == self.bounds[c][1]]
        pd.DataFrame([dict(feature=c, value=self.bounds[c][0], scope='finite_values_all_scanned_rows')
                      for c in constants], columns=['feature', 'value', 'scope']).to_csv(
                          tables / 'constant_features.csv', index=False, encoding='utf-8-sig')
        decisions.extend([
            f'| Duplicate | {duplicates:,} dòng theo phép so sánh của báo cáo | Chưa xóa; xác minh nguồn và ngăn trùng giữa split. |',
            f'| Thiếu nhãn | {self.counts.get("<MISSING>", 0):,} dòng | Giữ riêng; quarantine trước huấn luyện, không đổi thành attack. |',
            '| Nhãn lỗi encoding / nhãn lạ | Chưa có danh sách nhãn hợp lệ để xác nhận | Đối chiếu nhãn gốc, mapping có kiểm tra; không tự gộp. |',
            f'| Cột hằng trên giá trị hữu hạn | {len(constants)} cột; xem tables/constant_features.csv | Kiểm tra missing/inf và xác nhận trên train trước khi loại. |',
            '| Cột lặp | Chưa xác minh equality toàn tập; xem ma trận tương quan | Correlation cao không đồng nghĩa trùng cột; chưa loại. |',
            '| Ngoại lai | Xem tables/outliers.csv; tính trên mẫu tổng quan | Không mặc định loại: có thể là tín hiệu tấn công. |',
            '| Metadata | IP/timestamp/index nếu có | Giữ làm khóa kiểm toán/chia nhóm; chưa chọn làm feature. |',
            '', 'Số ô lỗi có thể chồng lấn trên cùng dòng; không cộng để suy ra số dòng phải loại.',
        ])
        (target / 'quality_decisions.md').write_text('\n'.join(decisions), encoding='utf-8')
        parts.append('[Quyết định chất lượng và giới hạn](quality_decisions.md)')
        return '\n\n'.join(parts)
