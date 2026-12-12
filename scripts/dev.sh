#!/usr/bin/env bash
# Promptcut dev launcher. Starts API + web concurrently.
# Requires: ffmpeg installed, python 3.11+, node 20+, a filled-in .env.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -f "$ROOT/.env" ]; then
  echo "Missing .env — copy .env.example and fill in keys first."
  exit 1
fi

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg not installed — install with: brew install ffmpeg"
  exit 1
fi

cd "$ROOT/api"
if [ ! -d .venv ]; then
  echo "Creating Python venv…"
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q -r requirements.txt

cd "$ROOT/web"
if [ ! -d node_modules ]; then
  echo "Installing npm deps…"
  npm install
fi

cd "$ROOT"
cleanup() { pkill -P $$ || true; }
trap cleanup EXIT

(cd "$ROOT/api" && source .venv/bin/activate && uvicorn main:app --reload --port 8000) &
API_PID=$!
(cd "$ROOT/web" && npm run dev) &
WEB_PID=$!

echo
echo "  API  → http://localhost:8000/docs"
echo "  Web  → http://localhost:3000"
echo
echo "Press Ctrl+C to stop."
wait $API_PID $WEB_PID
