"""Copy a completed benchmark run to data/processed/<dataset>/current.

Uses only the Python standard library. Existing current is replaced after the
new copy has been checked; the source run is preserved.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import tempfile


PROCESSED_ROOT = Path(__file__).resolve().parents[1] / "data" / "processed"
REQUIRED_FILES = (
    "run_config.json", "source_manifest.json", "feature_schema.json",
    "label_mapping.json", "window_config.json", "preprocessor.pkl",
    "manifest.sqlite", "common_targets.csv", "shards.csv",
)


def is_link(path):
    return path.is_symlink() or path.is_junction()


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def promote(run_dir):
    root = PROCESSED_ROOT.resolve()
    # Only accept the project's explicit dataset/benchmark_200k/run layout.
    source = run_dir.absolute()
    if any(is_link(path) for path in (source, source.parent, source.parent.parent)):
        raise ValueError("Run path must not use symlinks or directory junctions")
    source = source.resolve(strict=True)
    relative = source.relative_to(root)
    if len(relative.parts) != 3 or relative.parts[1] != "benchmark_200k":
        raise ValueError("Expected data/processed/<dataset>/benchmark_200k/<run_id>")
    if not source.is_dir():
        raise ValueError("Run path must be a directory")
    if (source / "FAILED.json").exists():
        raise ValueError("Cannot promote a failed run")
    if not any((source / name).is_file() for name in ("OFFLINE_COMPLETED", "COMPLETED")):
        raise ValueError("Run must have OFFLINE_COMPLETED or COMPLETED (pilots excluded)")
    for name in REQUIRED_FILES:
        if not (source / name).is_file():
            raise ValueError(f"Missing required file: {name}")
    if not list((source / "flow_shards").glob("features_*.npy")):
        raise ValueError("Missing feature shards")

    source_files = []
    for path in source.rglob("*"):
        if is_link(path):
            raise ValueError(f"Run contains a symlink or junction: {path}")
        if path.is_file():
            source_files.append(path.relative_to(source))

    dataset_dir = source.parent.parent
    current = dataset_dir / "current"
    if is_link(current) or (current.exists() and not current.is_dir()):
        raise ValueError("Existing current must be a regular directory")
    if current.exists() and any(is_link(path) for path in current.rglob("*")):
        raise ValueError("Existing current contains a symlink or junction")

    size = sum((source / path).stat().st_size for path in source_files)
    if shutil.disk_usage(dataset_dir).free < size + 16 * 1024**2:
        raise OSError("Not enough free space to stage the complete benchmark copy")

    staging = Path(tempfile.mkdtemp(prefix=".current-stage-", dir=dataset_dir))
    backup = None
    try:
        print(f"Copying {source} ({size / 1024**2:.2f} MiB)")
        shutil.copytree(source, staging, dirs_exist_ok=True)
        hashes = {}
        for path in source_files:
            digest = file_hash(source / path)
            if file_hash(staging / path) != digest:
                raise OSError(f"Copy checksum mismatch: {path}")
            hashes[path.as_posix()] = digest
        provenance = {
            "source_run_id": source.name,
            "source_run_relative": source.relative_to(root.parent.parent).as_posix(),
            "dataset": relative.parts[0],
            "copied_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_files_sha256": hashes,
        }
        (staging / "CURRENT_SOURCE.json").write_text(
            json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if current.exists():
            backup = Path(tempfile.mkdtemp(prefix=".current-backup-", dir=dataset_dir))
            backup.rmdir()
            current.rename(backup)
        try:
            staging.rename(current)
        except OSError:
            if backup is not None:
                backup.rename(current)
                backup = None
            raise
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    if backup is not None:
        try:
            shutil.rmtree(backup)
        except OSError as error:
            print(f"Current is ready, but old backup remains at {backup}: {error}")
    print(f"Ready: {current}")
    print(f"Verified {len(source_files)} copied files with SHA-256; source run preserved.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True, help="Completed benchmark run")
    args = parser.parse_args()
    try:
        promote(args.run_dir)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
