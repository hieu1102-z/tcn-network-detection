"""Portable-bundle checks: copies and temporary outputs stay under model_depoy."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest


from _bootstrap import APP
REPO = APP.parent


class PackagingTests(unittest.TestCase):
    def isolated_app(self, root):
        destination = Path(root) / "standalone with spaces" / "ứng dụng demo"
        destination.mkdir(parents=True)
        for path in APP.iterdir():
            if path.is_file() and path.suffix in {".py", ".json", ".ps1", ".sh", ".md"}:
                shutil.copy2(path, destination / path.name)
        for directory in ("static", "bundles", "docs", "tests", "fixtures"):
            shutil.copytree(APP / directory, destination / directory,
                            ignore=shutil.ignore_patterns("__pycache__"))
        return destination

    def run_isolated(self, app, code):
        # The audit hook sees open() calls through Python/NumPy/joblib/PyTorch,
        # and turns an accidental read of the original checkout into a failure.
        # Installed libraries in .venv remain available and are never copied.
        prefix = """
import os, sys
from pathlib import Path
forbidden = [Path(p).resolve() for p in FORBIDDEN]
def block_research_reads(event, args):
    if event != 'open' or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    path = Path(os.fsdecode(args[0])).resolve()
    if any(path == base or base in path.parents for base in forbidden):
        raise RuntimeError('Standalone application accessed original research file: ' + str(path))
sys.addaudithook(block_research_reads)
"""
        paths = [str(REPO / name) for name in ("artifacts", "data", "src", "notebooks")]
        script = "FORBIDDEN = " + repr(paths) + "\n" + textwrap.dedent(prefix) + textwrap.dedent(code)
        environment = os.environ.copy()
        environment.pop("PYTHONPATH", None)
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        result = subprocess.run([sys.executable, "-X", "utf8", "-B", "-c", script],
                                cwd=app, env=environment, capture_output=True,
                                text=True, encoding="utf-8", timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + "\n" + result.stderr)
        return result.stdout

    def test_standalone_copy_predicts_all_six_models_without_original_files(self):
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="portable-", dir=runtime) as temporary:
            app = self.isolated_app(temporary)
            output = self.run_isolated(app, """
import json
import inference
from server import sample_csv
catalog = inference.discover()
engine = inference.InferenceEngine()
completed = []
for dataset in catalog['datasets']:
    csv_path = Path('sample_' + dataset['id'] + '.csv')
    csv_path.write_bytes(sample_csv(dataset['id'], catalog))
    for model in dataset['models']:
        result = engine.predict(csv_path, dataset['id'], model['id'])
        assert result['summary']['processed_rows'] == 5
        assert result['summary']['rejected_rows'] == 0
        assert len(result['records']) == 5
        assert [row['valid_length'] for row in result['records']] == [1, 2, 3, 4, 5]
        assert all(row['predicted_label'] in dataset['labels'] for row in result['records'])
        completed.append(dataset['id'] + '/' + model['id'])
print(json.dumps(completed))
""")
            completed = json.loads(output.strip())
            self.assertEqual(len(completed), 6)

    def test_changed_or_missing_parameter_is_rejected_before_inference(self):
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="integrity-", dir=runtime) as temporary:
            app = self.isolated_app(temporary)
            self.run_isolated(app, """
from inference import InferenceEngine, bundle_dir
directory = bundle_dir('cicids2017')
checkpoint = directory / 'A2_tcn_attention' / 'best_model.pt'
original = checkpoint.read_bytes()
checkpoint.write_bytes(original + b'changed')
try:
    InferenceEngine().load_bundle('cicids2017', 'A2_tcn_attention')
except ValueError:
    pass
else:
    raise AssertionError('Changed checkpoint was silently accepted')
checkpoint.write_bytes(original)
(directory / 'scaler.joblib').unlink()
try:
    InferenceEngine().load_bundle('cicids2017', 'A2_tcn_attention')
except (ValueError, FileNotFoundError):
    pass
else:
    raise AssertionError('Missing scaler was silently accepted')
""")


if __name__ == "__main__":
    unittest.main()
