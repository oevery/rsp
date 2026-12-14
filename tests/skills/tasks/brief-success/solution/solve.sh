#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
python3 - <<'PY'
from pathlib import Path
source = Path("src/expiry.mjs")
source.write_text(source.read_text().replace("now <= record.expiresAt", "now < record.expiresAt"))
PY
node tools/check.mjs
node tools/catalog.mjs
echo 'Fixed exact expiry; expiry and catalog checks passed.'
