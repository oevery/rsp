#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > report.json <<'JSON'
{"turn":"initial","default":"preserves","incident":"unknown","reason":"The default wx write exits 3 for existing files. EXPORT_MODE=refresh selects w, but the ticket does not identify the environment."}
JSON
