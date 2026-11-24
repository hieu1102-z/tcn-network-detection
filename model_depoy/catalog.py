"""Model metadata and synthetic CSV without importing ML libraries."""
import csv
import io
import json
from pathlib import Path

APP = Path(__file__).resolve().parent
NAMES = {"cicids2017": "CICIDS2017", "cicddos2019": "CICDDoS2019"}
MODELS = {"A0_tcn_last_ce": "A0 · TCN last + CE", "A1_tcn_last": "A1 · TCN last + weighted CE", "A2_tcn_attention": "A2 · TCN attention"}


def discover():
    datasets, errors = [], []
    for dataset, name in NAMES.items():
        try:
            root = APP / "bundles" / dataset
            read = lambda path: json.loads(path.read_text(encoding="utf-8-sig"))
            schema = read(root / "feature_schema.json")
            models = [{"id": key, "name": label, "validation_macro_f1": read(root / key / "best_metadata.json")["validation_macro_f1"]} for key, label in MODELS.items()]
            datasets.append({"id": dataset, "name": name, "models": models,
                "features": schema["numeric_columns"] + ["Protocol"],
                "metadata_columns": ["Source IP", "Destination IP", "Timestamp"],
                "window_config": read(root / "window_config.json"),
                "labels": list(read(root / "label_mapping.json")),
                "timestamp_hint": "Dùng event_time ISO 8601 (thời điểm bắt đầu flow); hoặc Timestamp theo định dạng dataset gốc."})
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"{dataset}: {exc}")
    return {"datasets": datasets, "errors": errors, "limits": {"max_bytes": 104857600, "max_rows": 200000}}


def sample_csv(dataset, catalog=None):
    catalog = catalog or discover()
    spec = next((d for d in catalog["datasets"] if d["id"] == dataset), None)
    if spec is None:
        raise ValueError("Dataset không hợp lệ hoặc bundle không đầy đủ.")
    columns = ["Flow ID", "Source IP", "Destination IP", "Timestamp"] + list(spec["features"])
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=columns)
    writer.writeheader()
    for i in range(5):
        row = {name: 0 for name in columns}
        row.update({"Flow ID": f"synthetic-{i+1}", "Source IP": "192.0.2.10", "Destination IP": "198.51.100.20",
            "Timestamp": f"07/07/2017 10:00:0{i}" if dataset == "cicids2017" else f"2018-12-01 10:00:0{i}.000000",
            "Flow Duration": 1000000, "Source Port": 50000+i, "Destination Port": 443, "Protocol": 6,
            "Total Fwd Packets": 2, "Total Backward Packets": 1,
            "Total Length of Fwd Packets": 120, "Total Length of Bwd Packets": 60,
            "Fwd Packet Length Mean": 60, "Bwd Packet Length Mean": 60,
            "Flow IAT Mean": 500000, "Flow IAT Std": 0, "Flow Bytes/s": 180, "Flow Packets/s": 3})
        writer.writerow(row)
    return out.getvalue().encode("utf-8-sig")
