#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
fi
echo "Starting Raff (رفّ المحفوظات) at http://127.0.0.1:8000 ..."
.venv/bin/python raff.py serve --host 127.0.0.1 --port 8000
