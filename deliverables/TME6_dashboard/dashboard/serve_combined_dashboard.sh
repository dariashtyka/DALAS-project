#!/bin/sh
set -eu

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$PROJECT_ROOT"

if [ -x "$HOME/.pyenv/versions/3.10.14/bin/voila" ]; then
    VOILA_BIN="$HOME/.pyenv/versions/3.10.14/bin/voila"
else
    VOILA_BIN=$(command -v voila || true)
fi

if [ -z "$VOILA_BIN" ] || [ ! -x "$VOILA_BIN" ]; then
    printf '%s\n' "Voilà is not available. Install it in the notebook's Python 3.10.14 environment with: python -m pip install voila" >&2
    exit 1
fi

exec "$VOILA_BIN" notebooks/combined_visualization_dashboards.ipynb \
    --no-browser \
    --Voila.ip=127.0.0.1 \
    --port=8866
