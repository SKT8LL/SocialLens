#!/usr/bin/env bash
set -euo pipefail

CMD="${1:-}";

case "$CMD" in
  install)
    uv sync
    ;;
  app)
    uv run streamlit run app.py
    ;;
  api)
    uv run uvicorn api.main:app --reload --port 8000
    ;;
  test)
    uv run --with pytest python -m pytest -q
    ;;
  *)
    echo "Usage: scripts/dev.sh [install|app|api|test]"
    exit 1
    ;;
 esac
