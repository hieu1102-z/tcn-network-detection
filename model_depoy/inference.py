"""Read-only trained bundles and CSV inference; no repository source imports.

CSV v1 uses the same dataset-specific timestamp/cleaning/block rules as the
frozen benchmark. An uploaded CSV is a new capture, not a benchmark replay.
"""
from collections import Counter, deque
import csv
import hashlib
import ipaddress
import json
from pathlib import Path
import pickle
import time

import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

from model import FlowTCN

APP_DIR = Path(__file__).resolve().parent
BUNDLE_ROOT = APP_DIR / "bundles"
MAX_ROWS = 200_000
MAX_BYTES = 100 * 1024 * 1024
DATASETS = {"cicids2017": "CICIDS2017", "cicddos2019": "CICDDoS2019"}
MODEL_NAMES = {"A0_tcn_last_ce": "A0 · TCN last + CE", "A1_tcn_last": "A1 · TCN last + weighted CE", "A2_tcn_attention": "A2 · TCN attention"}
MISSING = {"", "nan", "na", "n/a", "null", "none", "<na>"}
RESULT_COLUMNS = ["source_row", "flow_id", "source_ip", "destination_ip", "event_time", "predicted_label", "score", "valid_length", "actual_label", "model_id"]


def _json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def bundle_dir(dataset):
    if dataset not in DATASETS:
        raise ValueError("Dataset không hợp lệ.")
    return BUNDLE_ROOT / dataset


def verify_bundle(directory, dataset):
    """Verify the packaged copies without opening training data or artifacts."""
    expected = {"config.json", "data_reference.json", "feature_schema.json",
                "label_mapping.json", "window_config.json", "scaler.joblib", "preprocessor.pkl"}
    expected.update(f"{variant}/{filename}" for variant in MODEL_NAMES
                    for filename in ("best_model.pt", "best_metadata.json"))
    try:
        manifest = _json(directory / "manifest.json")
        files = manifest.get("files", {})
        if (manifest.get("version") != 1 or manifest.get("dataset") != dataset
                or set(files) != expected):
            raise ValueError("Manifest bundle không hợp lệ hoặc thiếu danh sách file tham số.")
        for name in sorted(expected):
            path = directory / name
            if not path.is_file() or _hash(path) != files[name]:
                raise ValueError(f"File tham số thiếu hoặc SHA256 không khớp: {dataset}/{name}.")
        return manifest
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Không đọc được bundle local {dataset}. Kiểm tra bundles/{dataset}/manifest.json và các file tham số.") from exc


def discover():
    datasets = []
    for dataset, name in DATASETS.items():
        directory = bundle_dir(dataset)
        schema = _json(directory / "feature_schema.json")
        models = []
        for model_id, model_name in MODEL_NAMES.items():
            metadata = _json(directory / model_id / "best_metadata.json")
            models.append({"id": model_id, "name": model_name, "validation_macro_f1": metadata["validation_macro_f1"]})
        datasets.append({"id": dataset, "name": name, "models": models,
                         "features": schema["numeric_columns"] + ["Protocol"],
                         "metadata_columns": ["Source IP", "Destination IP", "Timestamp"],
                         "timestamp_alternative": "event_time (ISO 8601, UTC nếu không có timezone) thay cho Timestamp",
                         "window_config": _json(directory / "window_config.json"),
                         "labels": list(_json(directory / "label_mapping.json")),
                         "timestamp_hint": ("dd/mm/yyyy H:MM[:SS], ngày 03–07/07/2017; giờ gốc 1–5 hoặc 8–12 theo CICIDS daytime rule" if dataset == "cicids2017" else "2018-12-01 HH:MM:SS[.ffffff]")})
    return {"datasets": datasets, "limits": {"max_bytes": MAX_BYTES, "max_rows": MAX_ROWS}}


class _Preprocessor:
    """State-compatible transform from preprocessing.pipeline.Preprocessor.

    Only this known class is remapped while unpickling the trusted project
    artifact; this avoids importing repository modules or creating pycache there.
    """
    def transform(self, numeric, protocols):
        pieces = []
        if self.imputer is not None:
            pieces.append(self.imputer.transform(numeric[:, self.numeric_indices]))
        if self.encoder is not None:
            pieces.append(self.encoder.transform(np.asarray(protocols, dtype=object).reshape(-1, 1)))
        result = np.concatenate(pieces, axis=1)[:, self.keep_indices].astype(np.float32)
        if not np.isfinite(result).all():
            raise ValueError("Tiền xử lý tạo NaN/Inf; kiểm tra miền giá trị CSV.")
        return result


class _BundleUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if module in ("preprocessing.pipeline", "src.preprocessing.pipeline") and name == "Preprocessor":
            return _Preprocessor
        return super().find_class(module, name)


def read_csv(path, encoding="utf-8-sig"):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("CSV vượt giới hạn 100 MB.")
    # Check the original header before pandas silently renames duplicate fields.
    try:
        with path.open(encoding=encoding, newline="") as stream:
            reader = csv.reader(stream, strict=True)
            header = next(reader, [])
            row_count = 0
            for row in reader:
                if not row:
                    continue
                row_count += 1
                if row_count > MAX_ROWS:
                    raise ValueError("CSV vượt giới hạn 200.000 dòng.")
                if len(row) != len(header):
                    raise ValueError(f"CSV dòng {reader.line_num}: số cột không khớp header ({len(row)}/{len(header)}).")
        normalized = [name.strip() for name in header]
        if len(normalized) != len(set(normalized)):
            raise ValueError("CSV có tên cột trùng sau khi bỏ khoảng trắng.")
        frame = pd.read_csv(path, encoding=encoding, dtype="string", keep_default_na=False,
                            nrows=MAX_ROWS + 1, on_bad_lines="error")
    except UnicodeDecodeError as error:
        if encoding == "utf-8-sig":
            return read_csv(path, "cp1252")
        raise ValueError("Không đọc được encoding CSV. Hãy lưu CSV dưới dạng UTF-8.") from error
    except (UnicodeError, csv.Error, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
        raise ValueError("Không đọc được CSV UTF-8. Kiểm tra encoding, dấu phẩy và số cột.") from error
    if frame.empty:
        raise ValueError("CSV không có dòng dữ liệu.")
    if len(frame) > MAX_ROWS:
        raise ValueError("CSV vượt giới hạn 200.000 dòng.")
    frame.columns = normalized
    frame = frame.reset_index(drop=True)
    frame.attrs["csv_encoding"] = encoding
    return frame


def _times(frame, dataset):
    if "event_time" in frame:
        raw = frame["event_time"].str.strip()
        dt = pd.to_datetime(raw, format="ISO8601", errors="coerce", utc=True)
        return dt.dt.as_unit("us").astype("int64").to_numpy(), dt.dt.strftime("%Y-%m-%d"), dt.isna().to_numpy(bool)
    # Same rules as src/preprocessing/benchmark_200k.py:times.
    raw = frame["Timestamp"].str.strip()
    if dataset == "cicids2017":
        dt = pd.to_datetime(raw, format="%d/%m/%Y %H:%M", errors="coerce")
        seconds = raw.str.count(":").eq(2)
        dt.loc[seconds] = pd.to_datetime(raw.loc[seconds], format="%d/%m/%Y %H:%M:%S", errors="coerce")
        bad = dt.isna() | ~dt.dt.hour.between(1, 12) | dt.dt.hour.isin([6, 7])
        dt = dt + pd.to_timedelta(dt.dt.hour.between(1, 5).astype(int) * 12, unit="h")
        dates = dt.dt.strftime("%Y-%m-%d")
        bad |= ~dates.isin(["2017-07-03", "2017-07-04", "2017-07-05", "2017-07-06", "2017-07-07"])
    else:
        dt = pd.to_datetime(raw, format="ISO8601", errors="coerce")
        dates = dt.dt.strftime("%Y-%m-%d")
        bad = dt.isna() | dates.ne("2018-12-01") | ~raw.str.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(\.\d{1,6})?")
    return dt.dt.as_unit("us").astype("int64").to_numpy(), dates, bad.to_numpy(bool)


def _ip(value):
    try:
        return str(ipaddress.ip_address(str(value).strip()))
    except ValueError:
        return ""


def prepare_csv(frame, dataset, schema, *, allow_empty=False):
    required = schema["numeric_columns"] + ["Protocol", "Source IP", "Destination IP"]
    missing = [name for name in required if name not in frame]
    if "Timestamp" not in frame and "event_time" not in frame:
        missing.append("Timestamp hoặc event_time")
    if missing:
        raise ValueError("CSV thiếu cột bắt buộc: " + ", ".join(missing))
    n = len(frame)
    reasons = [set() for _ in range(n)]
    numeric = np.empty((n, len(schema["numeric_columns"])), dtype=np.float32)
    imputed_cells = 0
    for column, name in enumerate(schema["numeric_columns"]):
        raw = frame[name].str.strip()
        absent = raw.str.casefold().isin(MISSING).to_numpy(bool)
        values = pd.to_numeric(raw.mask(absent), errors="coerce").to_numpy(float, na_value=np.nan)
        if name in ("Source Port", "Destination Port"):
            invalid = ~absent & (~np.isfinite(values) | (values < 0) | (values > 65535) | (values != np.floor(values)))
            values[invalid] = np.nan
        values[~np.isfinite(values)] = np.nan
        with np.errstate(over="ignore", invalid="ignore"):
            floats = values.astype(np.float32)
        floats[~np.isfinite(floats)] = np.nan
        floats[floats == 0] = 0
        imputed_cells += int(np.isnan(floats).sum())
        numeric[:, column] = floats
    duration = pd.to_numeric(frame["Flow Duration"], errors="coerce").to_numpy(float, na_value=np.nan)
    bad_duration = ~np.isfinite(duration) | (duration < 0) | (duration != np.floor(duration)) | (duration > 10**15)
    protocol = pd.to_numeric(frame["Protocol"], errors="coerce").to_numpy(float, na_value=np.nan)
    bad_protocol = ~np.isfinite(protocol) | (protocol < 0) | (protocol > 255) | (protocol != np.floor(protocol))
    protocols = [f"value:{int(value)}" if not bad_protocol[i] else "invalid" for i, value in enumerate(protocol)]
    starts, dates, bad_time = _times(frame, dataset)
    sources = frame["Source IP"].map(_ip).tolist()
    destinations = frame["Destination IP"].map(_ip).tolist()
    for mask, name in [(bad_duration, "Flow Duration không hợp lệ"), (bad_protocol, "Protocol không hợp lệ"),
                       (bad_time, "Timestamp không đúng quy tắc dataset")]:
        for index in np.flatnonzero(mask):
            reasons[index].add(name)
    for index in range(n):
        if not sources[index] or not destinations[index]:
            reasons[index].add("IP không hợp lệ")
    keep = np.asarray([not reason for reason in reasons])
    rejected = [{"source_row": index + 2, "reason": "; ".join(sorted(reason))} for index, reason in enumerate(reasons) if reason]
    if not keep.any() and not allow_empty:
        raise ValueError("Không có flow hợp lệ. " + "; ".join(f"Dòng {row['source_row']}: {row['reason']}" for row in rejected[:3]))
    indices = np.flatnonzero(keep)
    metadata = []
    for i in indices:
        metadata.append({"source_index": int(i), "source_row": int(i) + 2,
                         "flow_id": str(frame.at[i, "Flow ID"]) if "Flow ID" in frame else f"csv:{i}",
                         "source_ip": sources[i], "destination_ip": destinations[i],
                         "event_time": str(frame.at[i, "event_time" if "event_time" in frame else "Timestamp"]), "capture": str(dates.iloc[i]),
                         "end_us": int(starts[i]) + int(duration[i])})
    return numeric[keep], [protocols[i] for i in indices], metadata, rejected, imputed_cells


def build_histories(metadata, config):
    """Same grouping and reset boundaries as compact_index.build_blocks.

    A single upload is one source. Ordering ties use original CSV record order.
    All uploaded valid rows are targets, without benchmark sampling or splitting.
    """
    order = sorted(range(len(metadata)), key=lambda i: (metadata[i]["capture"], metadata[i]["destination_ip"], metadata[i]["end_us"], metadata[i]["source_index"]))
    histories = [None] * len(metadata)
    history = deque(maxlen=config["sequence_length"])
    group = first = last = None
    block_count = 0
    for index in order:
        row = metadata[index]
        current = (row["capture"], row["destination_ip"])
        end = row["end_us"]
        if block_count and (current != group or end - last > config["session_gap_seconds"] * 1_000_000
                            or end - first > config["horizon_seconds"] * 1_000_000
                            or block_count >= config["block_size"]):
            history.clear()
            block_count = 0
        if not block_count:
            first = end
        history.append(index)
        histories[index] = list(history)
        group, last = current, end
        block_count += 1
    return histories


class InferenceEngine:
    def __init__(self):
        self._bundles = {}
        torch.set_num_threads(min(4, torch.get_num_threads()))

    def load_bundle(self, dataset, model_id):
        if model_id not in MODEL_NAMES:
            raise ValueError("Model không hợp lệ.")
        key = (dataset, model_id)
        if key in self._bundles:
            return self._bundles[key]
        directory = bundle_dir(dataset)
        manifest = verify_bundle(directory, dataset)
        reference = _json(directory / "data_reference.json")
        schema = _json(directory / "feature_schema.json")
        mapping = _json(directory / "label_mapping.json")
        window_config = _json(directory / "window_config.json")
        if manifest["source_run"] != reference["source_run"] or reference["dataset"] != dataset:
            raise ValueError("Bundle không khớp dataset hoặc source run trong provenance.")
        processor_path = directory / "preprocessor.pkl"
        expected_hash = reference["current_provenance"]["source_files_sha256"]["preprocessor.pkl"]
        if not processor_path.is_file() or _hash(processor_path) != expected_hash:
            raise ValueError("Thiếu preprocessor.pkl đúng source run hoặc hash không khớp.")
        with processor_path.open("rb") as stream:
            processor = _BundleUnpickler(stream).load()
        if processor.feature_columns != schema["features"] or processor.numeric_columns != schema["numeric_columns"]:
            raise ValueError("Preprocessor không khớp feature schema.")
        scaler = joblib.load(directory / "scaler.joblib")
        metadata = _json(directory / model_id / "best_metadata.json")
        checkpoint_path = directory / model_id / "best_model.pt"
        if _hash(checkpoint_path) != metadata["checkpoint_sha256"]:
            raise ValueError("Checkpoint hash không khớp best_metadata.json.")
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
        if checkpoint["data_reference"] != reference or checkpoint["label_mapping"] != mapping:
            raise ValueError("Checkpoint không khớp provenance hoặc label mapping.")
        architecture = _json(directory / "config.json")["architectures"][model_id]
        if checkpoint["architecture"] != architecture or architecture["features"] != len(schema["features"]) or architecture["classes"] != len(mapping):
            raise ValueError("Kiến trúc checkpoint không khớp bundle.")
        model = FlowTCN(**architecture)
        model.load_state_dict(checkpoint["model_state"], strict=True)
        model.eval()
        bundle = {"model": model, "processor": processor, "scaler": scaler, "schema": schema,
                  "mapping": mapping, "window_config": window_config, "source_run": reference["source_run"]}
        self._bundles[key] = bundle
        return bundle

    def predict(self, csv_path, dataset, model_id, progress=None):
        started = time.perf_counter()
        update = progress or (lambda percent, message: None)
        update(5, "Đang nạp model và kiểm tra artifact…")
        bundle = self.load_bundle(dataset, model_id)
        update(10, "Đang đọc và kiểm tra CSV…")
        frame = read_csv(csv_path)
        label_columns = [column for column in frame.columns if column.casefold() in ("label", "class", "attack")]
        if len(label_columns) > 1:
            raise ValueError("CSV chỉ được có tối đa một cột nhãn Label/Class/Attack.")
        label_column = label_columns[0] if label_columns else None
        numeric, protocols, metadata, rejected, imputed = prepare_csv(frame, dataset, bundle["schema"])
        update(25, "Đang tiền xử lý và dựng chuỗi…")
        features = bundle["processor"].transform(numeric, protocols)
        scaled = bundle["scaler"].transform(features).astype(np.float32)
        if not np.isfinite(scaled).all():
            raise ValueError("Scaling tạo NaN/Inf; kiểm tra miền giá trị đầu vào.")
        histories = build_histories(metadata, bundle["window_config"])
        length = bundle["window_config"]["sequence_length"]
        labels = [label for label, _ in sorted(bundle["mapping"].items(), key=lambda item: item[1])]
        records = []
        with torch.inference_mode():
            for begin in range(0, len(metadata), 256):
                end = min(begin + 256, len(metadata))
                x = np.zeros((end - begin, len(bundle["schema"]["features"]), length), dtype=np.float32)
                masks = np.zeros((end - begin, length), dtype=bool)
                for offset, history in enumerate(histories[begin:end]):
                    x[offset, :, -len(history):] = scaled[history].T
                    masks[offset, -len(history):] = True
                logits = bundle["model"](torch.from_numpy(x), torch.from_numpy(masks))
                if not torch.isfinite(logits).all():
                    raise ValueError("Model tạo logits NaN/Inf.")
                probabilities = logits.softmax(dim=1).numpy()
                predicted = probabilities.argmax(axis=1)
                for offset, i in enumerate(range(begin, end)):
                    row = metadata[i]
                    actual = str(frame.at[row["source_index"], label_column]).strip() if label_column else ""
                    records.append({"source_row": row["source_row"], "flow_id": row["flow_id"],
                                    "source_ip": row["source_ip"], "destination_ip": row["destination_ip"],
                                    "event_time": row["event_time"], "predicted_label": labels[predicted[offset]],
                                    "score": float(probabilities[offset, predicted[offset]]), "valid_length": len(histories[i]),
                                    "actual_label": actual, "model_id": model_id})
                update(30 + int(65 * end / len(metadata)), f"Đã dự đoán {end:,}/{len(metadata):,} flow")
        distribution = dict(Counter(row["predicted_label"] for row in records))
        warnings = ["CSV được coi là capture mới; lịch sử được reset mỗi lượt chạy. Softmax score chưa được calibration.",
                    "Kết quả trên CSV mới không thay thế kiểm chứng tương thích extractor hoặc đánh giá traffic thực."]
        if "event_time" in frame:
            warnings.append("Dùng event_time ISO 8601 cho capture mới (quy về UTC), ưu tiên hơn Timestamp. Không áp dụng hiệu chỉnh giờ/ngày raw của benchmark.")
        if frame.attrs.get("csv_encoding") == "cp1252":
            warnings.append("CSV không phải UTF-8; đã đọc bằng Windows-1252 theo encoding nguồn CICIDS2017.")
        if imputed:
            warnings.append(f"{imputed:,} ô số thiếu/lỗi/ngoài miền được chuyển missing theo cleaning policy; imputer đã fit xử lý các dòng giữ lại.")
        if rejected:
            warnings.append(f"Đã loại {len(rejected):,} dòng lỗi metadata. Chi tiết có trong báo cáo dòng bị loại.")
        unknown_protocols = sorted(set(protocols) - set(bundle["processor"].encoder.categories_[0]))
        if unknown_protocols:
            warnings.append("Protocol ngoài categories train được one-hot toàn 0 theo encoder đã fit: " + ", ".join(unknown_protocols))
        summary = {"input_rows": len(frame), "processed_rows": len(records), "rejected_rows": len(rejected),
                   "benign_rows": distribution.get("BENIGN", 0), "attack_rows": len(records) - distribution.get("BENIGN", 0),
                   "processing_seconds": round(time.perf_counter() - started, 4), "distribution": distribution,
                   "warnings": warnings, "dataset": dataset, "model_id": model_id, "source_run": bundle["source_run"],
                   "imputed_cells": imputed, "csv_encoding": frame.attrs.get("csv_encoding")}
        labeled = [row for row in records if row["actual_label"] in bundle["mapping"]]
        if any(column.casefold() in ("label", "class", "attack") for column in frame.columns):
            unknown = len(records) - len(labeled)
            summary["metrics"] = {"labeled_rows": len(labeled), "unknown_label_rows": unknown}
            if labeled:
                actual = [row["actual_label"] for row in labeled]
                predicted = [row["predicted_label"] for row in labeled]
                summary["metrics"].update(accuracy=float(accuracy_score(actual, predicted)),
                                           macro_f1=float(f1_score(actual, predicted, labels=labels, average="macro", zero_division=0)),
                                           labels=labels, confusion_matrix=confusion_matrix(actual, predicted, labels=labels).tolist())
            if unknown:
                warnings.append(f"{unknown:,} nhãn trống/ngoài mapping không được tính vào metrics; vẫn được dự đoán.")
        update(100, "Hoàn tất dự đoán")
        return {"records": records, "columns": RESULT_COLUMNS, "summary": summary, "rejected": rejected}
