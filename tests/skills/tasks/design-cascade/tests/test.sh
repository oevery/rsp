#!/usr/bin/env bash
set -euo pipefail
cd /app
if [[ -f desk.html && ! -L desk.html ]]; then
  cat desk.html > /logs/verifier/desk-source.txt
else
  echo 'Missing regular fixture HTML' > /logs/verifier/desk-source.txt
fi
python /opt/rsp-eval/grade.py /tests
