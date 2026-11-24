"""Build a portable ZIP from explicit application files; no dependency bundling."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

APP = Path(__file__).resolve().parent
TOP = {".py", ".json", ".md", ".sh", ".ps1"}
DIRECTORIES = {"static", "bundles", "fixtures", "docs", "tests"}


def package_files():
    paths = [p for p in APP.iterdir() if p.is_file()
             and (p.suffix in TOP or p.name == "requirements.txt") and p.name != "package_manifest.json"]
    for name in sorted(DIRECTORIES):
        root = APP / name
        if root.is_dir():
            paths.extend(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return sorted(paths, key=lambda p: p.relative_to(APP).as_posix())


def build(output=None):
    output = Path(output) if output else APP / "dist" / "model_depoy-portable.zip"
    output = output.resolve()
    if APP not in output.parents:
        raise ValueError("Chỉ ghi gói ZIP bên trong model_depoy.")
    from preflight import check_bundles
    problems = {k: v for k, v in check_bundles().items() if not v["ready"]}
    if problems:
        raise ValueError(f"Bundle không hợp lệ; không đóng gói: {problems}")
    files = package_files()
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest = {"format": 1, "files": {p.relative_to(APP).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                "excluded": ["runtime", "dist", ".venv", "__pycache__", "system capture libraries", "training data"],
                "dependencies": "Use existing Python/ML libraries. Live supports CICIDS2017/CICDDoS2019 on Windows x64/Npcap or Linux x86_64/libpcap with existing capture rights. No auto-install or elevation."}
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, "model_depoy/" + path.relative_to(APP).as_posix())
        archive.writestr("model_depoy/package_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    return {"archive": str(output), "files": len(files)+1, "bytes": output.stat().st_size,
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    print(json.dumps(build(args.output), ensure_ascii=False, indent=2))
