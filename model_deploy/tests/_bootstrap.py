"""Resolve application paths for discovery, package imports and direct tests."""
from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
TESTS = APP / "tests"
sys.dont_write_bytecode = True
for directory in (APP, TESTS):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))
