"""Read-only, standard-library access to persisted Live capture results.

Prediction scans retain only the requested page, not a second copy of a session.
This module deliberately does not import the model or capture implementations.
"""
from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re


SESSION_ID_PATTERN = r"(?:[0-9]{8}-[a-f0-9]{12}|[a-f0-9]{32})"
FILES = {"predictions": "predictions.csv", "flows": "flows.csv",
         "rejected": "rejected_flows.csv", "health": "health.jsonl"}
TERMINAL = {"completed", "incomplete", "failed"}


class HistoryError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def pagination(page=1, page_size=25):
    try:
        page, page_size = int(page), int(page_size)
    except (ValueError, TypeError, OverflowError):
        raise HistoryError("Số trang hoặc số hàng mỗi trang không hợp lệ.") from None
    if page < 1 or page_size not in {25, 50, 100}:
        raise HistoryError("Trang phải từ 1; số hàng mỗi trang là 25, 50 hoặc 100.")
    return page, page_size


def _iso_mtime(path):
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()


def _time_sort(value):
    try:
        instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if instant.tzinfo is None:
            instant = instant.replace(tzinfo=timezone.utc)
        return instant.timestamp()
    except (ValueError, TypeError, AttributeError, OverflowError, OSError):
        return 0


def _count(value):
    if isinstance(value, bool):
        return None
    try:
        number = int(value)
        return number if number >= 0 else None
    except (TypeError, ValueError, OverflowError):
        return None


class LiveHistory:
    def __init__(self, root, active_status=None):
        self.root = Path(root).resolve()
        self.active_status = active_status or (lambda session_id: None)

    def _directory(self, session_id):
        if not isinstance(session_id, str) or not re.fullmatch(SESSION_ID_PATTERN, session_id):
            raise HistoryError("Không tìm thấy phiên Live đã lưu.", 404)
        directory = (self.root / session_id).resolve()
        if self.root not in directory.parents or not directory.is_dir():
            raise HistoryError("Không tìm thấy phiên Live đã lưu.", 404)
        return directory

    def _file(self, directory, filename):
        path = (directory / filename).resolve()
        if self.root not in path.parents or directory not in path.parents:
            raise HistoryError("File kết quả trỏ ra ngoài thư mục phiên được phép.", 404)
        return path

    def _finalizing_files(self, directory):
        return [name for name in ("predictions.finalizing", "flows.finalizing", "rejected_flows.finalizing")
                if self._file(directory, name).exists()]

    def _busy(self, session_id, directory, summary=None):
        status = self.active_status(session_id)
        if status and status not in TERMINAL:
            return status if isinstance(status, str) else "running"
        if self._finalizing_files(directory):
            # An I/O failure can leave a temporary file after the capture has
            # already stopped. A confirmed terminal state makes the saved CSV
            # available without replacing/deleting either version of the file.
            if status in TERMINAL:
                return None
            if summary is None:
                summary, _ = self._read_summary(directory)
            saved_status = summary.get("status") or summary.get("session_status")
            if saved_status not in TERMINAL:
                return "stopping"
        return None

    def _guard(self, session_id, directory):
        if self._busy(session_id, directory):
            raise HistoryError("Phiên đang chạy hoặc đang hoàn tất ghi file. Hãy chờ phiên kết thúc rồi làm mới lịch sử.", 409)

    @staticmethod
    def _reader(source):
        reader = csv.DictReader(source, strict=True)
        header = reader.fieldnames
        if not header or not {"flow_id", "predicted_label"}.issubset(header):
            raise HistoryError("predictions.csv thiếu tiêu đề flow_id hoặc predicted_label.", 422)
        if len(header) != len(set(header)) or any(not name for name in header):
            raise HistoryError("predictions.csv có tên cột trống hoặc trùng nhau.", 422)
        return reader

    @staticmethod
    def _valid_record(record, reader):
        if None in record or any(value is None for value in record.values()):
            raise HistoryError(f"predictions.csv sai số cột tại dòng {reader.line_num}; không thể đọc đủ kết quả.", 422)
        return record

    def _preview(self, path):
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = self._reader(source)
            row = next(reader, None)
            return self._valid_record(row, reader) if row is not None else {}

    def _read_summary(self, directory):
        warnings, summary = [], {}
        summary_path = self._file(directory, "summary.json")
        try:
            raw = json.loads(summary_path.read_text(encoding="utf-8-sig"))
            if not isinstance(raw, dict):
                raise ValueError("summary must be an object")
            # Reject non-finite JSON, even if a manually edited file contains it.
            json.dumps(raw, allow_nan=False)
            text_fields = ("status", "session_status", "dataset", "model", "model_id",
                           "started_at", "ended_at", "session_quality")
            if any(raw.get(name) is not None and not isinstance(raw[name], str) for name in text_fields):
                raise ValueError("invalid metadata type")
            if raw.get("distribution") is not None and not isinstance(raw["distribution"], dict):
                raise ValueError("invalid distribution")
            summary = raw
        except FileNotFoundError:
            warnings.append("Thiếu summary.json; metadata chưa đầy đủ.")
        except (OSError, ValueError, TypeError, UnicodeError):
            warnings.append("Không đọc được summary.json; metadata chưa đầy đủ.")
        return summary, warnings

    def detail(self, session_id):
        directory = self._directory(session_id)
        summary, warnings = self._read_summary(directory)
        preview = {}
        summary_path = self._file(directory, "summary.json")

        files = {}
        for kind, filename in FILES.items():
            try:
                files[kind] = self._file(directory, filename).is_file()
            except (HistoryError, OSError):
                files[kind] = False
                warnings.append(f"Không truy cập được file {filename} trong thư mục phiên.")

        busy = self._busy(session_id, directory, summary=summary)
        if not busy and self._finalizing_files(directory):
            warnings.append("Còn file .finalizing từ bước ghi trước; phiên đã kết thúc, đang đọc file kết quả đã lưu. Các file được giữ nguyên.")
        readable = files["predictions"] and not busy
        if busy:
            warnings.append("Phiên đang chạy hoặc đang hoàn tất ghi file; kết quả lịch sử chưa sẵn sàng.")
        elif not files["predictions"]:
            warnings.append("Phiên chưa có file predictions.csv có thể đọc.")
        else:
            try:
                preview = self._preview(self._file(directory, FILES["predictions"]))
            except HistoryError as exc:
                warnings.append(str(exc))
                readable = False
            except (OSError, UnicodeError, csv.Error) as exc:
                warnings.append("Không đọc được predictions.csv: " + str(exc))
                readable = False

        current_status = self.active_status(session_id)
        status = busy or (current_status if current_status in TERMINAL else None) or summary.get("status") or summary.get("session_status")
        if status not in TERMINAL and not busy:
            status = "unfinished"
            warnings.append("Không xác nhận được trạng thái kết thúc; đây có thể là kết quả của phiên bị gián đoạn.")
        started_at = summary.get("started_at")
        estimated = not isinstance(started_at, str) or not _time_sort(started_at)
        if estimated:
            started_at = _iso_mtime(summary_path if summary_path.is_file() else directory)
            warnings.append("Thời gian hiển thị được ước tính từ thời gian sửa file/thư mục.")
        model = summary.get("model") or summary.get("model_id") or preview.get("model") or preview.get("model_id")
        count = _count(summary.get("prediction_count", summary.get("total", summary.get("processed_rows"))))
        return {"id": session_id, "started_at": started_at, "ended_at": summary.get("ended_at"),
                "dataset": summary.get("dataset") or preview.get("dataset") or None,
                "model": model or None, "status": status,
                "session_quality": summary.get("session_quality") or preview.get("session_quality") or "unknown",
                "prediction_count": count, "metadata_warnings": warnings, "estimated_time": estimated,
                "readable": bool(readable), "files": files, "summary": summary}

    def list_sessions(self, page=1, page_size=25):
        page, page_size = pagination(page, page_size)
        sessions = []
        if self.root.is_dir():
            for entry in self.root.iterdir():
                if not re.fullmatch(SESSION_ID_PATTERN, entry.name):
                    continue
                try:
                    metadata = self.detail(entry.name)
                except (HistoryError, OSError):
                    # Invalid/escaped directory entries are not sessions exposed by this API.
                    continue
                metadata.pop("summary", None)
                sessions.append(metadata)
        sessions.sort(key=lambda row: (_time_sort(row["started_at"]), row["id"]), reverse=True)
        start = (page - 1) * page_size
        return {"sessions": sessions[start:start + page_size], "total": len(sessions),
                "page": page, "page_size": page_size}

    def results(self, session_id, page=1, page_size=25, **criteria):
        page, page_size = pagination(page, page_size)
        filters = {}
        for name in ("source_ip", "destination_ip", "predicted_label"):
            value = criteria.get(name, "")
            if not isinstance(value, str):
                raise HistoryError("Bộ lọc phải là chuỗi ký tự.")
            filters[name] = value.strip()
        directory = self._directory(session_id)
        self._guard(session_id, directory)
        path = self._file(directory, FILES["predictions"])
        if not path.is_file():
            raise HistoryError("Phiên chưa có predictions.csv.", 404)
        before = path.stat()
        rows, total, unfiltered_total, distribution = [], 0, 0, Counter()
        first = (page - 1) * page_size
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as source:
                reader = self._reader(source)
                for record in reader:
                    self._valid_record(record, reader)
                    unfiltered_total += 1
                    distribution[record["predicted_label"]] += 1
                    if all(not value or record.get(name) == value for name, value in filters.items()):
                        if first <= total < first + page_size:
                            rows.append(record)
                        total += 1
        except (UnicodeError, csv.Error) as exc:
            raise HistoryError("Không đọc đủ predictions.csv; file có thể bị hỏng: " + str(exc), 422) from None
        except OSError as exc:
            raise HistoryError("Không đọc được predictions.csv: " + str(exc), 409) from None
        self._guard(session_id, directory)
        after = path.stat()
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise HistoryError("File kết quả đã thay đổi trong lúc đọc. Hãy làm mới và thử lại.", 409)
        return {"rows": rows, "total": total, "unfiltered_total": unfiltered_total,
                "page": page, "page_size": page_size, "labels": sorted(distribution),
                "distribution": dict(distribution)}

    def download_path(self, session_id, kind="predictions"):
        if kind not in FILES:
            raise HistoryError("Loại file lịch sử không hợp lệ.")
        directory = self._directory(session_id)
        self._guard(session_id, directory)
        path = self._file(directory, FILES[kind])
        if not path.is_file():
            raise HistoryError("Phiên chưa có file được yêu cầu.", 404)
        return path
