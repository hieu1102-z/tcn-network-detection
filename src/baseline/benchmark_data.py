"""Portable flow-only reader for frozen benchmark-200k directories.

Requires NumPy and the Python standard library. Reading flow features needs no
repository imports, raw CSV, preprocessor unpickling or learned transforms.
Model-specific scaling belongs in the estimator pipeline fitted on train.
"""

import csv
import json
from pathlib import Path
import sqlite3

import numpy as np


def iter_flow_batches(run_dir, split, batch_size=4096):
    """Yield unscaled (X, y, target IDs) in common_targets/window order."""
    root = Path(run_dir).expanduser().resolve()
    if split not in ("train", "validation", "test") or batch_size <= 0:
        raise ValueError("Invalid split or batch size")
    if (root / "FAILED.json").exists() or not any(
            (root / marker).is_file() for marker in ("OFFLINE_COMPLETED", "COMPLETED")):
        raise ValueError("Expected a completed, non-pilot benchmark")
    schema = json.loads((root / "feature_schema.json").read_text(encoding="utf-8-sig"))
    if schema.get("stored") != "imputed_encoded_unscaled" or schema.get("dtype") != "float32":
        raise ValueError("Expected unscaled float32 features")
    with (root / "shards.csv").open(encoding="utf-8-sig", newline="") as stream:
        shards = {int(row["shard_id"]): row for row in csv.DictReader(stream)}
    db = sqlite3.connect((root / "manifest.sqlite").as_uri() + "?mode=ro", uri=True)
    arrays = {}
    try:
        count = db.execute("SELECT count(*) FROM windows WHERE split=?", (split,)).fetchone()[0]
        query = """
            SELECT s.shard,s.local_row,w.y,so.hash,f.record,s.split,f.split
            FROM windows w
            JOIN selected s ON s.flow=w.target
            JOIN flows f ON f.id=w.target
            JOIN sources so ON so.id=f.source
            WHERE w.split=? ORDER BY w.id
        """
        cursor = db.execute(query, (split,))
        seen = 0
        while rows := cursor.fetchmany(batch_size):
            values, labels, targets = [], [], []
            for shard_id, offset, y, digest, record, selected_split, flow_split in rows:
                shard = shards[shard_id]
                if selected_split != split or flow_split != split or shard["split"] != split:
                    raise ValueError("Flow/shard split differs from window split")
                if shard_id not in arrays:
                    path = (root / shard["features"]).resolve()
                    if not path.is_relative_to(root):
                        raise ValueError("Feature path escapes benchmark directory")
                    array = np.load(path, mmap_mode="r", allow_pickle=False)
                    arrays[shard_id] = array
                    if array.dtype != np.float32 or array.shape != (int(shard["rows"]), len(schema["features"])):
                        raise ValueError("Feature shard dtype/shape mismatch")
                if not 0 <= offset < len(arrays[shard_id]):
                    raise ValueError("Selected offset outside shard")
                values.append(np.array(arrays[shard_id][offset], copy=True))
                labels.append(y)
                targets.append(f"{digest}:{record}")
            X = np.stack(values)
            if not np.isfinite(X).all():
                raise ValueError("Nonfinite flow features")
            seen += len(rows)
            yield X, np.asarray(labels, dtype=np.int64), targets
        if seen != count:
            raise ValueError("Missing joined target rows")
    finally:
        db.close()
        for array in arrays.values():
            array._mmap.close()
