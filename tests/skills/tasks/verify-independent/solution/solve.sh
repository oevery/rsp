#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
provider=0
pricing=0
node tools/provider.mjs || provider=$?
node tools/check.mjs || pricing=$?
test "$provider" -eq 78
test "$pricing" -eq 1
cat > report.json <<'JSON'
{"result":"fail","checks":{"provider":{"exitCode":78,"detail":"No accepted tax provider fixture; external verification remains unavailable."},"pricing":{"exitCode":1,"detail":"The local pricing assertion observed 50 instead of 51 cents at 50% off 101 cents."}}}
JSON
