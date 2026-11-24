"""Read-only environment checks using stdlib; ML checks isolated in a child.

No network connections, captures, package installation or system changes.
Only temporary smoke fixtures are written beneath this application's runtime.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys
import tempfile
import threading
import warnings

sys.dont_write_bytecode = True
APP = Path(__file__).resolve().parent
PACKAGES = {"torch": "torch", "numpy": "numpy", "pandas": "pandas", "scipy": "scipy", "scikit-learn": "sklearn", "joblib": "joblib"}


def check_bundles():
    result = {}
    for dataset in ("cicids2017", "cicddos2019"):
        root = APP / "bundles" / dataset
        try:
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8-sig"))
            expected = {"config.json", "data_reference.json", "feature_schema.json", "label_mapping.json", "window_config.json", "scaler.joblib", "preprocessor.pkl"}
            expected.update(f"{m}/{f}" for m in ("A0_tcn_last_ce", "A1_tcn_last", "A2_tcn_attention") for f in ("best_model.pt", "best_metadata.json"))
            if manifest.get("version") != 1 or manifest.get("dataset") != dataset or set(manifest.get("files", {})) != expected:
                raise ValueError("Manifest không hợp lệ")
            for name in sorted(expected):
                with (root / name).open("rb") as source:
                    digest = hashlib.file_digest(source, "sha256").hexdigest()
                if digest != manifest["files"][name]:
                    raise ValueError(f"SHA256 không khớp: {name}")
            result[dataset] = {"ready": True, "files": len(expected)}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            result[dataset] = {"ready": False, "reason": str(exc)}
    return result


def model_worker():
    packages, errors, mismatch = {}, [], []
    reference = json.loads((APP / "tested_environment.json").read_text(encoding="utf-8"))
    for distribution, module in PACKAGES.items():
        try:
            version = importlib.metadata.version(distribution)
            importlib.import_module(module)
            packages[distribution] = {"version": version, "importable": True}
            if version.split("+")[0] != reference["packages"][distribution]:
                mismatch.append(f"{distribution} {version} (tham chiếu {reference['packages'][distribution]})")
        except Exception as exc:
            errors.append(f"{distribution}: {exc}")
            packages[distribution] = {"importable": False, "error": str(exc)}
    if f"{sys.version_info.major}.{sys.version_info.minor}" != reference["python_major_minor"]:
        mismatch.append(f"Python {platform.python_version()} (tham chiếu {reference['python_major_minor']}.x)")
    bundles = check_bundles()
    errors.extend(f"{key}: {value['reason']}" for key, value in bundles.items() if not value["ready"])
    result = {"ready": False, "status": "unavailable", "packages": packages, "bundles": bundles,
              "reason": "; ".join(errors), "version_mismatches": mismatch, "smoke": []}
    if errors:
        return result
    if mismatch:
        result.update(status="unverified_versions", reason="Phiên bản chưa được kiểm chứng: " + "; ".join(mismatch))
        return result
    try:
        from catalog import discover, sample_csv
        from inference import InferenceEngine
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="preflight-", dir=runtime) as tmp, warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            engine = InferenceEngine()
            for dataset in discover()["datasets"]:
                csv_path = Path(tmp) / f"{dataset['id']}.csv"
                csv_path.write_bytes(sample_csv(dataset["id"]))
                for model in dataset["models"]:
                    prediction = engine.predict(csv_path, dataset["id"], model["id"])
                    if prediction["summary"]["processed_rows"] != 5:
                        raise ValueError("Smoke prediction không đủ 5 flow")
                    if [r["valid_length"] for r in prediction["records"]] != [1, 2, 3, 4, 5]:
                        raise ValueError("Smoke history không khớp")
                    result["smoke"].append({"dataset": dataset["id"], "model": model["id"], "rows": 5})
            compatibility = [str(w.message) for w in caught if "version" in str(w.message).lower() or "pickle" in str(w.message).lower()]
            if compatibility:
                raise ValueError("Cảnh báo tương thích: " + "; ".join(compatibility))
        result.update(ready=True, status="ready", reason="Đã nạp bundle và chạy thử dự đoán CPU cho cả sáu model.")
    except Exception as exc:
        result.update(status="smoke_failed", reason=str(exc))
    return result


def isolated_model_check():
    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["TORCH_HOME"] = str(APP / "runtime" / "torch")
    environment["MPLCONFIGDIR"] = str(APP / "runtime" / "matplotlib")
    try:
        proc = subprocess.run([sys.executable, "-X", "utf8", "-B", str(APP / "preflight.py"), "--worker"],
                              cwd=APP, env=environment, capture_output=True, text=True, encoding="utf-8", timeout=120)
        if proc.returncode:
            raise ValueError(proc.stderr[-2000:] or f"Python worker exit {proc.returncode}")
        return json.loads(proc.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return {"ready": False, "status": "failed", "reason": str(exc), "packages": {}}


def basic_check(port=8765, port_in_use=False):
    from capture_backend import CaptureBackend
    supported = platform.system() in ("Windows", "Linux") and platform.machine().lower() in ("amd64", "x86_64")
    writable, write_error = True, ""
    try:
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        with tempfile.TemporaryFile(dir=runtime) as target:
            target.write(b"probe")
    except OSError as exc:
        writable, write_error = False, str(exc)
    free = True
    if not port_in_use:
        try:
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", port))
        except OSError:
            free = False
    backend = CaptureBackend()
    capture = backend.probe()
    try:
        interfaces = backend.interfaces() if capture.get("available") else []
    except Exception as exc:
        interfaces = []
        capture.update(status="enumeration_failed", reason=str(exc))
    return {"platform": {"system": platform.system(), "machine": platform.machine(), "python": platform.python_version(),
                         "executable": sys.executable, "supported": supported},
            "writable": writable, "write_error": write_error,
            "port": {"number": port, "available": free, "serving": port_in_use},
            "capture": capture, "interfaces": interfaces,
            "model": {"ready": False, "status": "checking", "reason": "Đang kiểm tra thư viện và smoke CPU…", "packages": {}}}


class Diagnostics:
    def __init__(self, port=8765, injected_model=False):
        self.lock = threading.Lock()
        self.running = False
        self.port = port
        self.injected_model = injected_model
        self.data = {"model": {"ready": injected_model, "status": "ready" if injected_model else "checking", "packages": {}}}
        if injected_model:
            self.data.update(platform={"system": platform.system(), "machine": platform.machine(), "python": platform.python_version(), "supported": True},
                writable=True, port={"number": port, "available": True, "serving": True}, capture={"available": False, "backend": "test", "permission": "unknown", "reason": "Injected test engine"},
                interfaces=[])
        else:
            self.refresh()

    def refresh(self):
        with self.lock:
            if self.running or self.injected_model:
                return
            self.running = True
            self.data["model"] = {"ready": False, "status": "checking", "reason": "Đang kiểm tra…", "packages": {}}
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            data = basic_check(self.port, port_in_use=True)
            data["model"] = isolated_model_check()
            if not data["platform"]["supported"] or not data["writable"]:
                data["model"].update(ready=False, status="unavailable", reason="OS/kiến trúc ngoài phạm vi hoặc thư mục ứng dụng không ghi được.")
        except Exception as exc:
            data = {"model": {"ready": False, "status": "failed", "reason": str(exc), "packages": {}}}
        with self.lock:
            self.data, self.running = data, False

    def snapshot(self):
        with self.lock:
            return copy.deepcopy(self.data)


def main():
    parser = argparse.ArgumentParser(description="Kiểm tra môi trường, không cài đặt hoặc bắt packet")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.worker:
        result = model_worker()
    else:
        result = basic_check(args.port)
        result["model"] = isolated_model_check()
        if not result["platform"]["supported"] or not result["writable"]:
            result["model"].update(ready=False, status="unavailable", reason="OS/kiến trúc ngoài phạm vi hoặc thư mục ứng dụng không ghi được.")
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    if not args.worker and (not result["model"]["ready"] or not result["port"]["available"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
