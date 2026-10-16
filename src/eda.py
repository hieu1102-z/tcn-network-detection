"""Reusable exploratory data analysis for network-flow CSV files."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


DEFAULT_DATA_PATH = Path("data/raw/Syn.csv")
DEFAULT_OUTPUT_DIR = Path("reports/figures")
DEFAULT_REPORT_DIR = Path("reports")
DEFAULT_NROWS = 100_000


def eda(
    data_path: str | Path = DEFAULT_DATA_PATH,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    nrows: int | None = DEFAULT_NROWS,
    report_dir: str | Path = DEFAULT_REPORT_DIR,
) -> pd.DataFrame:
    """Load a network-flow CSV, print EDA results, and save a Markdown report."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    data_path = Path(data_path)
    output_dir = Path(output_dir)
    report_dir = Path(report_dir)
    if not data_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu: {data_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(data_path, nrows=nrows, low_memory=False)
    df.columns = df.columns.str.strip()

    print("===== 1. KÍCH THƯỚC DỮ LIỆU =====")
    print("File:", data_path)
    print("Số dòng:", len(df))
    print("Số cột:", len(df.columns))

    print("\n===== 2. DANH SÁCH CỘT =====")
    print(df.columns.tolist())

    print("\n===== 3. KIỂU DỮ LIỆU =====")
    print(df.dtypes)

    print("\n===== 4. 5 DÒNG ĐẦU =====")
    print(df.head())

    print("\n===== 5. GIÁ TRỊ THIẾU =====")
    missing = df.isna().sum().sort_values(ascending=False)
    print(missing[missing > 0])

    print("\n===== 6. DÒNG TRÙNG LẶP =====")
    print("Số dòng trùng:", df.duplicated().sum())

    label_candidates = [
        column
        for column in df.columns
        if column.strip().lower() in {"label", "class", "attack"}
    ]
    if not label_candidates:
        raise ValueError(
            "Không tìm thấy cột nhãn. Hãy kiểm tra tên cột trong danh sách ở trên."
        )

    label_column = label_candidates[0]
    df[label_column] = df[label_column].astype("string").str.strip()

    print("\n===== 7. PHÂN BỐ NHÃN =====")
    label_counts = df[label_column].value_counts(dropna=False)
    print(label_counts)

    print("\n===== 8. TỶ LỆ NHÃN (%) =====")
    print((label_counts / len(df) * 100).round(2))

    figure = plt.figure(figsize=(12, 6))
    label_counts.plot(kind="bar")
    plt.title("Phân bố nhãn trong dữ liệu khảo sát")
    plt.xlabel("Nhãn")
    plt.ylabel("Số dòng")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    figure_path = output_dir / f"{data_path.stem}.png"
    figure.savefig(figure_path, dpi=150)
    plt.close(figure)

    numeric = df.select_dtypes(include="number")
    print("\n===== 9. THỐNG KÊ ĐẶC TRƯNG SỐ =====")
    print(numeric.describe().T)

    print("\n===== 10. GIÁ TRỊ KHÔNG HỢP LỆ =====")
    print("NaN trong cột số:", numeric.isna().sum().sum())
    print("Giá trị vô cực:", (~np.isfinite(numeric.to_numpy())).sum())
    print("\nĐã lưu biểu đồ vào:", figure_path)

    report_path = report_dir / f"{data_path.stem}.md"
    report = f"""# Báo cáo EDA - `{data_path.name}`

## 1. Kích thước dữ liệu

- File: `{data_path}`
- Số dòng: **{len(df):,}**
- Số cột: **{len(df.columns):,}**
- Số dòng đọc tối đa: `{nrows if nrows is not None else 'toàn bộ file'}`

## 2. Danh sách cột

```text
{df.columns.tolist()}
```

## 3. Kiểu dữ liệu

```text
{df.dtypes.to_string()}
```

## 4. Năm dòng đầu tiên

```text
{df.head().to_string()}
```

## 5. Giá trị thiếu

```text
{missing[missing > 0].to_string() if (missing > 0).any() else 'Không phát hiện giá trị thiếu.'}
```

## 6. Dòng trùng lặp

- Số dòng trùng: **{int(df.duplicated().sum()):,}**

## 7. Phân bố nhãn

Cột nhãn: `{label_column}`

```text
{label_counts.to_string()}
```

## 8. Tỷ lệ nhãn

```text
{(label_counts / len(df) * 100).round(2).to_string()}
```

## 9. Thống kê đặc trưng số

```text
{numeric.describe().T.to_string()}
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **{int(numeric.isna().sum().sum()):,}**
- Giá trị vô cực: **{int((~np.isfinite(numeric.to_numpy())).sum()):,}**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `{figure_path}`
"""
    report_path.write_text(report, encoding="utf-8")
    print("Đã lưu báo cáo Markdown vào:", report_path)

    return df
