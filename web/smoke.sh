#!/bin/sh
# Smoke test: demo data serves through the API.
set -e
cd "$(dirname "$0")/.."
python3 web/serve.py 8799 >/dev/null 2>&1 & PID=$!
trap 'kill $PID' EXIT
sleep 1
curl -sf 127.0.0.1:8799/api/data | python3 -c "import json,sys; d=json.load(sys.stdin); assert len(d['runs'])==2, d; print('api ok:', len(d['runs']), 'demo runs')"
curl -sf 127.0.0.1:8799/ | grep -q "Principal Reps" && echo "page ok"
