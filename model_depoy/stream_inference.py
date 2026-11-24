"""Persistent completed-flow inference. Heavy dependencies load only on use."""
from collections import deque
from datetime import datetime
import ipaddress
import math
from flow_extractor import NUMERIC_COLUMNS


def validate_live_flow(flow):
    """Known input faults are recoverable; never impute a broken live flow."""
    for name in NUMERIC_COLUMNS + ["Protocol"]:
        if name not in flow or flow[name] is None or str(flow[name]).strip() == "":
            return "missing_feature", f"Thiếu feature: {name}"
        try:
            value = float(flow[name])
        except (TypeError, ValueError, OverflowError):
            return "invalid_feature", f"Feature không phải số: {name}"
        if not math.isfinite(value):
            return "non_finite_feature", f"Feature có NaN/Inf: {name}"
        if value > 3.4028234663852886e38:
            return "invalid_feature", f"Feature vượt miền float32: {name}"
        if value < 0:
            return "invalid_feature", f"Feature âm: {name}"
        if name in {"Source Port", "Destination Port", "Protocol", "Flow Duration", "Total Fwd Packets", "Total Backward Packets"} and value != int(value):
            return "invalid_feature", f"Feature phải là số nguyên: {name}"
        if name in {"Source Port", "Destination Port"} and value > 65535:
            return "invalid_feature", f"Port ngoài 0–65535: {name}"
        if name == "Protocol" and value not in (6, 17):
            return "invalid_feature", "Live chỉ nhận TCP/UDP"
        if name == "Flow Duration" and not 0 < value <= 10**15:
            return "invalid_duration", "Duration phải dương và trong miền hỗ trợ"
    if float(flow["Total Fwd Packets"]) + float(flow["Total Backward Packets"]) < 2:
        return "singleton", "Flow chưa đủ hai packet"
    try:
        for name in ("Source IP", "Destination IP"):
            ipaddress.IPv4Address(str(flow[name]))
        datetime.fromisoformat(str(flow["event_time"]).replace("Z", "+00:00"))
        if flow["Flow ID"] is None or not str(flow["Flow ID"]).strip():
            raise ValueError("Flow ID trống")
    except (KeyError, ValueError, TypeError, OverflowError):
        return "invalid_metadata", "IP, Flow ID hoặc thời gian flow không hợp lệ"
    return None


def _rejection(flow, index, reason, detail):
    return {"flow_index": index, "flow_id": flow.get("Flow ID", ""), "reason": reason, "detail": detail}


class StreamPredictor:
    def __init__(self, dataset, model_id, engine=None, max_states=10_000):
        import inference
        self.inference = inference
        self.dataset, self.model_id = dataset, model_id
        self.bundle = (engine or inference.InferenceEngine()).load_bundle(dataset, model_id)
        self.states = {}
        self.max_states = max_states
        self.total = 0
        self.last_end_us = None

    def predict(self, flows):
        """Convenience wrapper; Live uses predict_batch to record rejections."""
        return self.predict_batch(flows)["predictions"]

    def predict_batch(self, flows):
        result = {"predictions": [], "rejected": []}
        if not flows:
            return result
        import numpy as np
        import pandas as pd
        import torch
        accepted = []
        for index, flow in enumerate(flows):
            error = validate_live_flow(flow)
            if error:
                result["rejected"].append(_rejection(flow, index, *error))
            else:
                accepted.append(index)
        if not accepted:
            return result
        frame = pd.DataFrame([flows[index] for index in accepted]).astype("string")
        numeric, protocols, metadata, rejected, _ = self.inference.prepare_csv(
            frame, self.dataset, self.bundle["schema"], allow_empty=True)
        for item in rejected:
            original = accepted[item["source_row"] - 2]
            result["rejected"].append(_rejection(flows[original], original, "invalid_metadata", item["reason"]))
        if not metadata:
            return result
        # CSV cleaning normally imputes malformed numeric cells. For Live,
        # reject them before the fitted imputer can hide an input defect.
        finite_numeric = np.isfinite(numeric).all(axis=1)
        for index, row in enumerate(metadata):
            if not finite_numeric[index]:
                original = accepted[row["source_index"]]
                result["rejected"].append(_rejection(flows[original], original, "invalid_feature", "Feature số không hợp lệ sau cleaning"))
        numeric = numeric[finite_numeric]
        protocols = [value for index, value in enumerate(protocols) if finite_numeric[index]]
        metadata = [row for index, row in enumerate(metadata) if finite_numeric[index]]
        if not metadata:
            return result
        values = self.bundle["scaler"].transform(
            self.bundle["processor"].transform(numeric, protocols)).astype(np.float32)
        config = self.bundle["window_config"]
        length = config["sequence_length"]
        x = np.zeros((len(metadata), len(self.bundle["schema"]["features"]), length), np.float32)
        masks = np.zeros((len(metadata), length), bool)
        valid_lengths = []
        targets = []
        for index, row in enumerate(metadata):
            original = accepted[row["source_index"]]
            def reject(reason, detail):
                result["rejected"].append(_rejection(flows[original], original, reason, detail))
            if not np.isfinite(values[index]).all():
                reject("non_finite_scaled", "Feature sau preprocessing/scaling có NaN/Inf")
                continue
            end_us = row["end_us"]
            if self.last_end_us is not None and end_us < self.last_end_us:
                reject("late_flow", "Flow muộn hơn thứ tự đã dự đoán")
                continue
            key = (row["capture"], row["destination_ip"])
            state = self.states.get(key)
            if state is None:
                if len(self.states) >= self.max_states:
                    reject("history_limit", "Đạt giới hạn history; bỏ flow cần history mới")
                    continue
                state = {"history": deque(maxlen=length), "count": 0, "first": end_us, "last": end_us}
                self.states[key] = state
            if state["count"] and (end_us - state["last"] > config["session_gap_seconds"] * 1_000_000
                    or end_us - state["first"] > config["horizon_seconds"] * 1_000_000
                    or state["count"] >= config["block_size"]):
                state["history"].clear()
                state["count"] = 0
            if not state["count"]:
                state["first"] = end_us
            state["history"].append(values[index].copy())
            self.last_end_us = end_us
            state["last"] = end_us
            state["count"] += 1
            valid = len(state["history"])
            target_index = len(targets)
            targets.append((row, original))
            valid_lengths.append(valid)
            x[target_index, :, -valid:] = np.stack(list(state["history"])).T
            masks[target_index, -valid:] = True
        if not targets:
            return result
        labels = [name for name, _ in sorted(self.bundle["mapping"].items(), key=lambda pair: pair[1])]
        with torch.inference_mode():
            logits = self.bundle["model"](torch.from_numpy(x[:len(targets)]), torch.from_numpy(masks[:len(targets)]))
            if not torch.isfinite(logits).all():
                raise ValueError("Logits live có NaN/Inf.")
            scores = logits.softmax(dim=1).numpy()
        records = []
        for i, (row, original) in enumerate(targets):
            label_index = int(scores[i].argmax())
            records.append({"source_row": self.total + i + 2, "flow_index": original,
                "flow_id": row["flow_id"], "source_ip": row["source_ip"],
                "destination_ip": row["destination_ip"], "event_time": row["event_time"],
                "end_us": row["end_us"], "predicted_label": labels[label_index],
                "score": float(scores[i, label_index]), "valid_length": valid_lengths[i],
                "actual_label": "", "model_id": self.model_id,
                "close_reason": flows[original].get("close_reason", "unknown")})
        self.total += len(records)
        result["predictions"] = records
        return result
