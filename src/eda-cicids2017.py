"""EDA CICIDS2017: python src/eda-cicids2017.py --row 100000 --all.

--file creates one report per CSV. --chunk [N] enables bounded-memory scanning.
Markdown reports link to complete CSV tables and PNG figures.
"""

from __future__ import annotations

import argparse
import codecs
from pathlib import Path
import sys
import sqlite3
import tempfile
from collections import Counter
from eda_labels import LabelAnalysis

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
PREFERRED = [
    "Flow Duration", "Total Fwd Packets", "Total Backward Packets",
    "Total Length of Fwd Packets", "Total Length of Bwd Packets",
    "Flow Bytes/s", "Flow Packets/s", "Flow IAT Mean",
]


def nonnegative(value: str) -> int:
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("Giá trị phải >= 0.")
    return number


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("row", nargs="?", type=nonnegative,
                        help="Số dòng tối đa MỖI file; có thể dùng --row thay thế.")
    parser.add_argument("--row", "--rows", dest="row_option", type=nonnegative,
                        help="Mặc định 100000; 0 = toàn bộ file; nên dùng kèm --chunk.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--all", dest="mode", action="store_const", const="all",
                      help="Một báo cáo chung, có kiểm tra trùng giữa các file (mặc định).")
    mode.add_argument("--file", dest="mode", action="store_const", const="file",
                      help="Một báo cáo riêng cho từng CSV, xử lý lần lượt.")
    parser.set_defaults(mode="all")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/raw/cicids2017")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports/cicids2017/eda")
    parser.add_argument("--plot-sample", type=nonnegative, default=5000,
                        help="Số dòng tối đa cho scatter/pairplot (mặc định 5000).")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--encoding", default="cp1252",
                        help="Encoding CSV (mặc định cp1252 cho bản CICIDS2017 Windows; "
                             "dùng utf-8-sig nếu dữ liệu đã chuyển sang UTF-8).")
    parser.add_argument("--chunk", nargs="?", const=100000, type=nonnegative,
                        help="Đọc theo chunk N dòng; chỉ --chunk dùng 100000 dòng/chunk.")
    parser.add_argument("--sample-size", type=nonnegative, default=50000,
                        help="Số dòng mẫu giữ trong RAM khi chunking (mặc định 50000).")
    parser.add_argument('--label-sample-size', type=nonnegative, default=2000,
                        help='Số mẫu ngẫu nhiên tối đa mỗi nhãn cho EDA phân tầng (mặc định 2000).')
    args = parser.parse_args()
    if args.label_sample_size < 1:
        parser.error('--label-sample-size phải >= 1.')
    if args.row is not None and args.row_option is not None:
        parser.error("Chỉ truyền row vị trí hoặc --row, không truyền cả hai.")
    args.row = args.row_option if args.row_option is not None else args.row
    args.row = 100000 if args.row is None else args.row
    if args.plot_sample < 1:
        parser.error("--plot-sample phải >= 1.")
    if args.chunk == 0 or args.sample_size < 1:
        parser.error("--chunk và --sample-size phải >= 1.")
    try:
        codecs.lookup(args.encoding)
    except LookupError:
        parser.error(f"Encoding không hợp lệ: {args.encoding}")
    return args


def normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Keep repeated CICFlowMeter fields separate, including whitespace aliases."""
    names = [str(column).strip().lstrip("\ufeff") for column in frame.columns]
    reserved = set(names)
    used: set[str] = set()
    unique = []
    for name in names:
        candidate = name
        suffix = 1
        while candidate in used or (candidate != name and candidate in reserved):
            candidate = f"{name}__duplicate_{suffix}"
            suffix += 1
        used.add(candidate)
        unique.append(candidate)
    frame.columns = unique
    return frame


def load_csv(path: Path, row: int, encoding: str = "cp1252") -> pd.DataFrame:
    frame = normalize_columns(pd.read_csv(path, nrows=row or None, low_memory=False,
                                          encoding=encoding))
    if "Label" not in frame:
        raise ValueError(f"{path.name}: không có cột Label.")
    frame["Label"] = frame["Label"].astype("string").str.strip().replace("", pd.NA)
    return frame


class ChunkScan:
    """Streaming moments/counts, disk-backed duplicate keys, uniform priority sample."""

    def __init__(self, args: argparse.Namespace, database: Path):
        self.args = args
        self.rng = np.random.default_rng(args.seed)
        self.db = sqlite3.connect(database)
        self.db.execute("CREATE TABLE seen (key BLOB PRIMARY KEY) WITHOUT ROWID")
        self.db.execute("CREATE TABLE local (key BLOB PRIMARY KEY) WITHOUT ROWID")
        self.rows = 0
        self.missing = Counter()
        self.positive = Counter()
        self.negative = Counter()
        self.labels = Counter()
        self.label_analysis = LabelAnalysis(args.seed + 1, args.label_sample_size)
        self.moments: dict[str, tuple] = {}
        self.non_numeric: set[str] = set()
        self.dtypes: dict[str, set] = {}
        self.sample = pd.DataFrame()
        self.priorities = np.array([], dtype=float)
        self.head = pd.DataFrame()
        self.tail = pd.DataFrame()
        self.duplicates = 0
        self.within = 0
        self.duplicates_by_file = {}
        self.columns: list[str] | None = None

    def close(self) -> None:
        self.db.close()

    def scan_file(self, path: Path, file_index: int, file_count: int,
                  previous_rows: int = 0) -> dict:
        file_rows = 0
        file_duplicates = 0
        self.db.execute("DELETE FROM local")
        print(f"[{file_index}/{file_count}] Bắt đầu {path.name}", flush=True)
        # Strings give stable duplicate fingerprints across chunk dtype changes.
        with pd.read_csv(path, nrows=self.args.row or None, chunksize=self.args.chunk,
                         dtype="string", encoding=self.args.encoding) as reader:
            for chunk_index, raw in enumerate(reader, 1):
                raw = normalize_columns(raw)
                if raw.columns.duplicated().any() or "Label" not in raw:
                    raise ValueError(f"{path.name}: header trùng hoặc thiếu Label")
                raw["Label"] = raw["Label"].str.strip().replace("", pd.NA)
                if self.columns is None:
                    self.columns = list(raw.columns)
                elif set(raw.columns) != set(self.columns):
                    raise ValueError(f"{path.name}: schema khác nhau; chạy --file để khảo sát riêng")
                raw = raw[self.columns]
                if raw.empty:
                    continue
                n = len(raw)
                self.label_analysis.update(raw)
                self.missing.update(raw.isna().sum().to_dict())
                self.labels.update(raw["Label"].fillna("<MISSING>").value_counts().to_dict())
                parsed = raw.copy()
                for column in raw:
                    values = pd.to_numeric(raw[column], errors="coerce").astype(float)
                    failed = raw[column].notna() & values.isna()
                    if failed.any():
                        self.non_numeric.add(column)
                        self.dtypes.setdefault(column, set()).add("string")
                    else:
                        parsed[column] = values
                        self.dtypes.setdefault(column, set()).add("numeric")
                    self.positive[column] += int(values.eq(np.inf).sum())
                    self.negative[column] += int(values.eq(-np.inf).sum())
                    finite = values[np.isfinite(values)]
                    count = len(finite)
                    if count:
                        mean = float(finite.mean())
                        m2 = float(((finite - mean) ** 2).sum())
                        old_n, old_mean, old_m2, old_min, old_max = self.moments.get(
                            column, (0, 0., 0., np.inf, -np.inf))
                        total = old_n + count
                        delta = mean - old_mean
                        self.moments[column] = (
                            total, old_mean + delta * count / total,
                            old_m2 + m2 + delta**2 * old_n * count / total,
                            min(old_min, finite.min()), max(old_max, finite.max()))
                # Two independent ordered column hashes form a 128-bit fingerprint.
                dedup = raw[[c for c in raw if not c.lower().startswith("unnamed:")]]
                h1 = pd.util.hash_pandas_object(dedup, index=False).to_numpy()
                h2 = pd.util.hash_pandas_object(dedup.iloc[:, ::-1], index=False,
                                                hash_key="fedcba9876543210").to_numpy()
                keys = [row.tobytes() for row in np.column_stack([h1, h2])]
                before = self.db.total_changes
                self.db.executemany("INSERT OR IGNORE INTO seen VALUES (?)", ((k,) for k in keys))
                duplicates = n - (self.db.total_changes - before)
                self.duplicates += duplicates
                file_duplicates += duplicates
                before = self.db.total_changes
                self.db.executemany("INSERT OR IGNORE INTO local VALUES (?)", ((k,) for k in keys))
                self.within += n - (self.db.total_changes - before)
                self.db.commit()
                if len(self.head) < 5:
                    self.head = pd.concat([self.head, parsed.head(5 - len(self.head))], ignore_index=True)
                self.tail = pd.concat([self.tail, parsed.tail(5)], ignore_index=True).tail(5)
                # Keep the K smallest independent priorities: uniform sample across ALL chunks/files.
                priorities = self.rng.random(n)
                candidates = pd.concat([self.sample, parsed], ignore_index=True)
                priorities = np.concatenate([self.priorities, priorities])
                keep = min(len(priorities), self.args.sample_size)
                indices = np.argpartition(priorities, keep - 1)[:keep]
                self.sample = candidates.iloc[indices].reset_index(drop=True)
                self.priorities = priorities[indices]
                self.rows += n
                file_rows += n
                print(f"[{file_index}/{file_count}] {path.name} | chunk {chunk_index:,} | "
                      f"chunk_rows={n:,} | file_rows={file_rows:,} | "
                      f"total_rows={previous_rows + self.rows:,}", flush=True)
        self.duplicates_by_file[path.name] = file_duplicates
        print(f"[{file_index}/{file_count}] Xong {path.name}: {file_rows:,} dòng", flush=True)
        return {"file": path.name, "bytes_on_disk": path.stat().st_size,
                "rows_loaded": file_rows, "columns": len(self.columns or [])}


def code_table(frame: pd.DataFrame | pd.Series, limit: int | None = None) -> str:
    if limit is not None:
        frame = frame.head(limit)
    return "\n```text\n" + frame.to_string() + "\n```\n"


def report(frame: pd.DataFrame, inventory: pd.DataFrame, target: Path,
           args: argparse.Namespace, source_ids: pd.Series,
           scan: ChunkScan | None = None) -> Path:
    target.mkdir(parents=True, exist_ok=True)
    figures = target / "figures"
    tables = target / "tables"
    figures.mkdir(exist_ok=True)
    tables.mkdir(exist_ok=True)
    sections: list[str] = []

    def table(name: str, data: pd.DataFrame | pd.Series) -> str:
        data.to_csv(tables / f"{name}.csv", encoding="utf-8-sig")
        return f"[Bảng đầy đủ: {name}](tables/{name}.csv)\n"

    def figure(name: str, title: str, fig: plt.Figure, *, tight: bool = True) -> None:
        if tight:
            fig.tight_layout()
        fig.savefig(figures / f"{name}.png", dpi=130, bbox_inches="tight")
        plt.close(fig)
        sections.append(f"\n![{title}](figures/{name}.png)\n")

    sections.extend([
        "# Báo cáo EDA CICIDS2017\n",
        f"Encoding CSV: `{args.encoding}`. Các trường trùng tên được giữ riêng bằng hậu tố "
        "`.1` (pandas) hoặc `__duplicate_N` (sau strip khoảng trắng). "
        "Nhãn gốc được giữ để phân tích IDS nhiều loại tấn công, không gộp mọi nhãn thành DDoS. "
        "CSV không có timestamp/IP không đủ căn cứ để suy thứ tự thời gian từ vị trí dòng.\n",
        f"Chế độ: `{args.mode}`. Giới hạn mỗi CSV: **{args.row or 'toàn bộ'}** dòng. "
        f"Seed: {args.seed}. Thống kê áp dụng cho phần dữ liệu đã đọc. "
        "Khi có giới hạn, đây là các dòng đầu mỗi file, không phải mẫu đại diện ngẫu nhiên.\n",
        "## 1. Tổng quan dữ liệu\n",
        f"- Số file: {len(inventory):,}\n- Số dòng đã đọc: {scan.rows if scan else len(frame):,}\n"
        f"- Số cột sau hợp nhất schema: {len(frame.columns):,}\n"
        f"- Bộ nhớ DataFrame: {frame.memory_usage(deep=True).sum() / 1024**2:,.2f} MiB\n",
        table("files", inventory), code_table(inventory),
    ])
    schema = pd.DataFrame({"dtype": frame.dtypes.astype(str),
                           "non_null": frame.notna().sum()})
    if scan:
        schema = pd.DataFrame({
            "dtype": {c: "/".join(sorted(scan.dtypes.get(c, {"unknown"}))) for c in frame},
            "non_null": {c: scan.rows - scan.missing[c] for c in frame}})
        sections.append(
            f"**Chunking:** {args.chunk:,} dòng/chunk; đã quét {scan.rows:,} dòng. "
            f"Giữ mẫu ngẫu nhiên tối đa {args.sample_size:,} dòng (thực tế {len(frame):,}). "
            "Count/mean/std/min/max, missing, inf và nhãn tổng hợp trên toàn bộ dòng quét. "
            "Trung vị/phân vị, thống kê phi số, histogram, boxplot, tương quan và ngoại lai "
            "tính trên mẫu; số lượng/tỷ lệ ngoại lai chỉ mô tả mẫu, không phải tổng dataset. "
            "Duplicate dùng fingerprint 128-bit lưu SQLite trên đĩa, có xác suất va chạm rất nhỏ. "
            "Fingerprint so sánh biểu diễn chuỗi gốc (sau strip nhãn), nên 1 và 1.0 "
            "được xem là khác nhau khi cách ghi trong CSV khác nhau. "
            "Bộ nhớ DataFrame ở trên là bộ nhớ mẫu, chưa gồm chunk và bộ đệm.\n")
    sections.extend(["### Kiểu dữ liệu\n", table("schema", schema), code_table(schema),
                     "### Năm dòng đầu\n", code_table(scan.head if scan else frame.head()),
                     "### Năm dòng cuối\n", code_table(scan.tail if scan else frame.tail())])
    if frame.empty:
        sections.append("Không có bản ghi để tính thống kê hoặc vẽ biểu đồ.\n")
        path = target / "eda_report.md"
        path.write_text("\n".join(sections), encoding="utf-8")
        return path

    # IDs/indexes stay in overview and duplicate checks, never in feature statistics.
    metadata = {"Flow ID", "Source IP", "Destination IP", "Timestamp", "Label"}
    numeric_columns = [c for c in frame.select_dtypes(include="number").columns
                       if c not in metadata and not c.lower().startswith("unnamed:")]
    numeric = frame[numeric_columns].replace([np.inf, -np.inf], np.nan)
    sections.append("## 2. Thống kê mô tả\n")
    sections.append("Chỉ tính feature số trên giá trị hữu hạn; loại ID, index và nhãn. "
                    "std là độ lệch chuẩn mẫu (ddof=1); 50% là trung vị.\n")
    if not numeric.empty:
        stats = numeric.describe(percentiles=[.01, .05, .25, .5, .75, .95, .99]).T
        stats = stats.rename(columns={"50%": "median"})
        if scan:
            stats["quantile_sample_count"] = stats["count"]
            for column in stats.index:
                count, mean, m2, minimum, maximum = scan.moments.get(
                    column, (0, np.nan, np.nan, np.nan, np.nan))
                stats.loc[column, ["count", "mean", "std", "min", "max"]] = [
                    count, mean, np.sqrt(m2 / (count - 1)) if count > 1 else np.nan,
                    minimum, maximum]
            stats["quantiles_scope"] = "uniform_sample"
        sections.extend([table("descriptive_statistics", stats), code_table(stats)])
    else:
        sections.append("Không có feature số.\n")
    categorical = frame.select_dtypes(exclude="number")
    if not categorical.empty:
        sections.extend(["### Thống kê cột phi số\n",
                         table("categorical_statistics", categorical.describe().T),
                         code_table(categorical.describe().T)])

    sections.append("## 3. Giá trị thiếu, vô cực và trùng lặp\n")
    quality = pd.DataFrame({"missing_count": frame.isna().sum(),
                            "missing_pct": frame.isna().mean() * 100})
    raw_numbers = frame.select_dtypes(include="number")
    quality["positive_inf"] = raw_numbers.eq(np.inf).sum().reindex(frame.columns, fill_value=0)
    quality["negative_inf"] = raw_numbers.eq(-np.inf).sum().reindex(frame.columns, fill_value=0)
    if scan:
        for column in frame:
            quality.loc[column] = [scan.missing[column],
                                   scan.missing[column] / scan.rows * 100,
                                   scan.positive[column], scan.negative[column]]
    sections.extend([table("missing_and_infinity", quality), code_table(quality)])
    # Ignore exported row indexes and provenance so they cannot hide repeated flows.
    duplicate_columns = [c for c in frame.columns if not c.lower().startswith("unnamed:")]
    duplicates = frame.duplicated(subset=duplicate_columns)
    within_count = 0
    for _, ids in source_ids.groupby(source_ids, sort=False).groups.items():
        within_count += int(frame.loc[ids].duplicated(subset=duplicate_columns).sum())
    duplicates_by_file = pd.DataFrame({"source": source_ids, "duplicate": duplicates})
    duplicates_by_file = duplicates_by_file.groupby("source")["duplicate"].sum().to_frame()
    duplicate_count = int(duplicates.sum())
    duplicate_pct = duplicates.mean() * 100
    if scan:
        duplicate_count = scan.duplicates
        duplicate_pct = scan.duplicates / scan.rows * 100
        within_count = scan.within
        duplicates_by_file = pd.Series(scan.duplicates_by_file, name="duplicate").to_frame()
    sections.extend([
        f"- Dòng lặp sau lần xuất hiện đầu: **{duplicate_count:,}** "
        f"({duplicate_pct:.3f}%).\n"
        f"- Dòng lặp tính riêng trong từng file: **{within_count:,}**.\n"
        f"- Số dòng lặp bổ sung do gộp các file: **{duplicate_count - within_count:,}**.\n"
        "So sánh toàn bộ cột sau chuẩn hóa header/nhãn, bỏ index `Unnamed:*` và nguồn file. "
        "Khác schema có thể khiến bản ghi không khớp. Không tự xóa bản ghi trùng hoặc ngoại lai.\n",
        table("duplicates_by_file", duplicates_by_file),
    ])
    numeric_available = [c for c in numeric if numeric[c].notna().any()]
    plot_columns = ([c for c in PREFERRED if c in numeric_available]
                    + [c for c in numeric_available if c not in PREFERRED])[:8]
    sections.append("## 4. Phân tích đơn biến\n")
    labels = frame["Label"].fillna("<MISSING>")
    label_counts = labels.value_counts().rename("count").to_frame()
    if scan:
        label_counts = pd.Series(scan.labels, name="count").sort_values(ascending=False).to_frame()
    label_counts["pct"] = label_counts["count"] / (scan.rows if scan else len(frame)) * 100
    sections.extend([table("labels", label_counts), code_table(label_counts)])
    fig, ax = plt.subplots(figsize=(10, 5))
    label_counts["count"].plot.bar(ax=ax, title="Label distribution")
    ax.set_ylabel("Rows")
    figure("labels", "Phân bố nhãn", fig)
    if args.mode == "all":
        fig, ax = plt.subplots(figsize=(12, 7))
        wedges, _, _ = ax.pie(
            label_counts["count"],
            autopct=lambda pct: f"{pct:.1f}%" if pct >= 2 else "",
            startangle=90,
            colors=sns.color_palette("husl", n_colors=len(label_counts)),
            wedgeprops={"edgecolor": "white", "linewidth": .5},
        )
        legend_labels = [
            f"{label}: {pct:.4g}%"
            for label, pct in label_counts["pct"].items()
        ]
        ax.legend(wedges, legend_labels, title="Label (%)",
                  loc="center left", bbox_to_anchor=(1, .5))
        ax.set_title("Label percentages (all scanned rows)")
        ax.set_aspect("equal")
        sections.append("Biểu đồ tròn dùng số đếm nhãn trên toàn bộ dòng đã quét, "
                        "kể cả khi chunking. Chú giải hiển thị tỷ lệ của mọi nhãn; "
                        "trên lát cắt chỉ ghi tỷ lệ từ 2% để tránh chồng chữ.\n")
        figure("labels_pie", "Tỷ lệ phần trăm nhãn trên toàn bộ dòng đã quét", fig)
    for column in [c for c in ["Protocol", "Source Port", "Destination Port"] if c in frame]:
        fig, ax = plt.subplots(figsize=(10, 4))
        frame[column].astype("string").fillna("<MISSING>").value_counts().head(20).plot.bar(ax=ax)
        ax.set_title(f"{column}: top 20 values")
        figure(f"categorical_{frame.columns.get_loc(column)}", column, fig)
    sections.append(f"Histogram và boxplot cho tối đa 8 feature: {', '.join(plot_columns)}. "
                    + ("Giá trị hữu hạn trên mẫu chunking; " if scan else "Toàn bộ giá trị hữu hạn đã đọc; ")
                    + "boxplot ẩn điểm fliers để dễ nhìn.\n")
    for index, column in enumerate(plot_columns):
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        values = numeric[column].dropna()
        axes[0].hist(values, bins=50)
        axes[0].set_title(f"Histogram: {column}")
        axes[1].boxplot(values, showfliers=False)
        axes[1].set_title(f"Boxplot: {column}")
        figure(f"univariate_{index}", column, fig)

    sections.append("## 5. Phân tích hai biến và đa biến\n")
    varying = [c for c in numeric_available if numeric[c].nunique() > 1]
    if len(varying) >= 2:
        correlation = numeric[varying].corr(method="pearson")
        sections.extend([("Ma trận Pearson dùng mẫu chunking, " if scan else
                          "Ma trận Pearson dùng toàn bộ phần dữ liệu đã đọc, ") +
                         "loại cột hằng; NaN/inf được bỏ theo từng cặp. "
                         "Tương quan không chứng minh quan hệ nhân quả hay giá trị dự báo.\n",
                         table("correlation_pearson", correlation)])
        corr_columns = varying[:30]
        fig, ax = plt.subplots(figsize=(14, 12))
        sns.heatmap(correlation.loc[corr_columns, corr_columns], ax=ax,
                    cmap="coolwarm", vmin=-1, vmax=1, center=0)
        ax.set_title("Pearson correlation (first 30 varying features)")
        figure("correlation_heatmap", "Heatmap tương quan, tối đa 30 cột", fig)
        pair_columns = ([c for c in plot_columns if c in varying]
                        + [c for c in varying if c not in plot_columns])[:4]
        sample = numeric[pair_columns].sample(n=min(len(frame), args.plot_sample),
                                               random_state=args.seed)
        sample = sample.copy()
        sample["Label"] = labels.loc[sample.index]
        sections.append(f"Scatter/pairplot: mẫu ngẫu nhiên {len(sample):,} dòng, "
                        f"seed={args.seed}; bỏ giá trị thiếu theo biểu đồ. "
                        "Lớp hiếm có thể vắng trên mẫu. Pairplot tối đa 4 feature.\n")
        fig, ax = plt.subplots(figsize=(9, 6))
        sns.scatterplot(data=sample, x=pair_columns[0], y=pair_columns[1],
                        hue="Label", alpha=.4, s=12, ax=ax)
        figure("scatter", "Scatter plot theo nhãn", fig)
        # hist diagonals handle constant/small per-class samples more reliably than KDE.
        grid = sns.pairplot(sample, vars=pair_columns, hue="Label", diag_kind="hist",
                            plot_kws={"alpha": .35, "s": 10})
        # PairGrid already reserves space for its legend outside the axes.
        figure("pairplot", "Pairplot theo nhãn", grid.figure, tight=False)
    else:
        sections.append("Không đủ hai feature số biến thiên để vẽ tương quan/scatter/pairplot.\n")

    sections.append("## 6. Phát hiện ngoại lai\n")
    sections.append("IQR: x < Q1 − 1,5×IQR hoặc x > Q3 + 1,5×IQR. "
                    "Z-score: |(x − mean)/std| > 3 với std mẫu. "
                    "Tỷ lệ tính trên số giá trị hữu hạn từng cột; cột hằng có Z-score count = 0. "
                    "Khi IQR = 0, mọi giá trị khác Q1 được gắn cờ IQR và cần xem xét riêng. "
                    "Ngoại lai là dấu hiệu khảo sát, có thể là lưu lượng tấn công hợp lệ.\n")
    outliers = []
    for column in numeric_available:
        values = numeric[column].dropna()
        q1, q3 = values.quantile([.25, .75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        iqr_count = int(((values < lower) | (values > upper)).sum())
        std = values.std()
        z_count = int(((values - values.mean()).abs() / std > 3).sum()) if std > 0 else 0
        outliers.append({"feature": column, "finite_count": len(values),
                         "q1": q1, "q3": q3, "iqr": iqr, "lower": lower, "upper": upper,
                         "iqr_count": iqr_count, "iqr_pct": iqr_count / len(values) * 100,
                         "zscore_count": z_count, "zscore_pct": z_count / len(values) * 100})
    if outliers:
        outlier_table = pd.DataFrame(outliers).set_index("feature").sort_values("iqr_pct", ascending=False)
        sections.extend([table("outliers", outlier_table), code_table(outlier_table)])
        fig, ax = plt.subplots(figsize=(10, 6))
        outlier_table[["iqr_pct", "zscore_pct"]].head(20).plot.barh(ax=ax)
        ax.set_xlabel("Outliers / finite values (%)")
        figure("outliers", "Top 20 feature theo tỷ lệ ngoại lai IQR", fig)
    else:
        sections.append("Không có giá trị số hữu hạn để kiểm tra ngoại lai.\n")
    sections.append("## Giới hạn diễn giải\n\n"
                    "Đây là EDA mô tả, chưa phải bước chọn feature hay preprocessing. "
                    "Không dùng thống kê toàn bộ dữ liệu để fit scaler, imputer hoặc chọn "
                    "ngưỡng mô hình trước khi chia train/validation/test. "
                    "Nhãn gốc được giữ nguyên ngoài strip khoảng trắng; thiếu nhãn vẫn là thiếu.\n")
    analysis = scan.label_analysis if scan else LabelAnalysis(args.seed + 1, args.label_sample_size)
    if scan is None:
        analysis.update(frame.reset_index(drop=True))
    sections.append(analysis.write(target, PREFERRED, frame, duplicate_count))
    path = target / "eda_report.md"
    path.write_text("\n".join(sections), encoding="utf-8")
    return path


def run_chunked(paths: list[Path], args: argparse.Namespace) -> None:
    groups = [paths] if args.mode == "all" else [[path] for path in paths]
    total_rows = 0
    for group in groups:
        target = (args.output_dir / "all" if args.mode == "all" else
                  args.output_dir / "files" / group[0].stem)
        target.mkdir(parents=True, exist_ok=True)
        # Disk-backed fingerprints are removed even when parsing/reporting fails.
        with tempfile.TemporaryDirectory(prefix="eda-chunks-", dir=target) as temporary:
            scan = ChunkScan(args, Path(temporary) / "duplicates.sqlite")
            try:
                inventory = []
                for path in group:
                    inventory.append(scan.scan_file(path, paths.index(path) + 1, len(paths), total_rows))
                sample = scan.sample.reindex(columns=scan.columns or [])
                for column in sample:
                    if column not in scan.non_numeric and column != "Label":
                        sample[column] = pd.to_numeric(sample[column], errors="coerce").astype(float)
                    else:
                        sample[column] = sample[column].astype("string")
                print(f"Đang tạo báo cáo {target}: quét {scan.rows:,} dòng, "
                      f"mẫu {len(sample):,} dòng ...", flush=True)
                result = report(sample, pd.DataFrame(inventory), target, args,
                                pd.Series("sample", index=sample.index), scan=scan)
                total_rows += scan.rows
                print(f"Đã ghi {result} | tổng đã quét mọi file={total_rows:,} dòng", flush=True)
            finally:
                scan.close()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    paths = sorted(args.data_dir.glob("*.csv"))
    if not paths:
        raise SystemExit(f"Không tìm thấy CSV trong {args.data_dir}")
    print(f"{len(paths)} CSV; row/file={args.row or 'ALL'}; mode={args.mode}", flush=True)
    if args.chunk is not None:
        run_chunked(paths, args)
        return
    print("Dữ liệu đã chọn được nạp vào RAM. --all giữ dữ liệu tất cả file; "
          "--row 0 cần đủ RAM; dùng --chunk để giới hạn bộ nhớ.", flush=True)
    batches: list[pd.DataFrame] = []
    inventory = []
    sources = []
    for path in paths:
        print(f"Đọc {path.name} ...", flush=True)
        frame = load_csv(path, args.row, args.encoding)
        entry = {"file": path.name, "bytes_on_disk": path.stat().st_size,
                 "rows_loaded": len(frame), "columns": len(frame.columns)}
        source = pd.Series(path.name, index=frame.index, dtype="string")
        if args.mode == "file":
            result = report(frame, pd.DataFrame([entry]), args.output_dir / "files" / path.stem,
                            args, source)
            print(f"Đã ghi {result}", flush=True)
        else:
            batches.append(frame)
            inventory.append(entry)
            sources.append(source)
    if args.mode == "all":
        frame = pd.concat(batches, ignore_index=True, sort=False)
        source = pd.concat(sources, ignore_index=True)
        del batches
        result = report(frame, pd.DataFrame(inventory), args.output_dir / "all", args, source)
        print(f"Đã ghi {result}", flush=True)


if __name__ == "__main__":
    main()
