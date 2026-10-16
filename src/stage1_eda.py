"""Command-line entry point for stage 1 exploratory data analysis."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from eda import eda


DEFAULT_DATA_DIR = Path("data/raw")
DEFAULT_FILE_NAME = "DrDos_UDP.csv"
DEFAULT_OUTPUT_DIR = Path("reports/figures")
DEFAULT_REPORT_DIR = Path("reports")
DEFAULT_NROWS = 500_000


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Khảo sát dữ liệu CSV cho giai đoạn 1."
    )
    parser.add_argument(
        "file_name",
        nargs="?",
        default=DEFAULT_FILE_NAME,
        help=(
            "Tên file CSV trong data/raw hoặc đường dẫn đến file CSV "
            f"(mặc định: {DEFAULT_FILE_NAME})."
        ),
    )
    parser.add_argument(
        "--nrows",
        type=int,
        default=DEFAULT_NROWS,
        help=f"Số dòng đọc (mặc định: {DEFAULT_NROWS:,}). Dùng 0 để đọc toàn bộ.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Thư mục chứa file CSV nếu chỉ truyền tên file.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Thư mục lưu biểu đồ.",
    )
    parser.add_argument(
        "--report-dir",
        type=Path,
        default=DEFAULT_REPORT_DIR,
        help="Thư mục lưu báo cáo Markdown.",
    )
    return parser.parse_args()


def resolve_data_path(file_name: str, data_dir: Path) -> Path:
    """Resolve a supplied file name or path without changing absolute paths."""
    candidate = Path(file_name)
    if candidate.is_absolute() or candidate.parent != Path("."):
        return candidate
    return data_dir / candidate


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    data_path = resolve_data_path(args.file_name, args.data_dir)
    nrows = None if args.nrows == 0 else args.nrows

    eda(
        data_path=data_path,
        output_dir=args.output_dir,
        report_dir=args.report_dir,
        nrows=nrows,
    )


if __name__ == "__main__":
    main()
