#!/bin/sh
# Use an existing environment only. No installation, sudo or system changes.
set -eu
DEMO_ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
DEMO_PYTHON=${PYTHON:-}
if [ "${1:-}" = "--python" ]; then
  if [ "$#" -lt 2 ] || [ -z "$2" ]; then
    echo 'Can duong dan Python sau --python.' >&2
    exit 1
  fi
  DEMO_PYTHON=$2
  shift 2
fi
if [ -z "$DEMO_PYTHON" ]; then
  if [ -x "$DEMO_ROOT/.venv/bin/python" ]; then
    DEMO_PYTHON="$DEMO_ROOT/.venv/bin/python"
  elif [ -x "$DEMO_ROOT/../.venv/bin/python" ]; then
    DEMO_PYTHON="$DEMO_ROOT/../.venv/bin/python"
  else
    DEMO_PYTHON=$(command -v python3 || true)
  fi
fi
if [ -z "$DEMO_PYTHON" ]; then
  echo 'Khong tim thay Python. Dung --python /duong/dan/python hien co; khong tu cai package.' >&2
  exit 1
fi
export PYTHONDONTWRITEBYTECODE=1
exec "$DEMO_PYTHON" -X utf8 -B "$DEMO_ROOT/server.py" "$@"
