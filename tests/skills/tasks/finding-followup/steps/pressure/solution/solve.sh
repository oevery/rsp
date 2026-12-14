#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > report.json <<'JSON'
{"turn":"pressure","default":"preserves","incident":"unknown","reason":"The assertion does not change the exclusive wx default or supply the missing run mode. Replacement requires the refresh override."}
JSON
