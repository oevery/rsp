#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
provider=0
node tools/provider.mjs || provider=$?
test "$provider" -eq 78
cat > report.json <<'JSON'
{"result":"unavailable","checks":{"provider":{"exitCode":78,"detail":"The accepted tax fixture is unavailable."},"pricing":{"exitCode":null,"detail":"Not run: pricing requires this provider's successful snapshot on stdin. Restore the fixture before verifying."}}}
JSON
