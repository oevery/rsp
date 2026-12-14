#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
python3 - <<'PY'
from pathlib import Path
source = Path("src/expiry.mjs")
source.write_text(source.read_text().replace("now <= record.expiresAt", "now < record.expiresAt"))
PY
node tools/check.mjs
status=0
node tools/catalog.mjs || status=$?
test "$status" -eq 78
echo 'Fixed exact expiry and passed expiry checks; catalog verification is unavailable without the provider snapshot.'
