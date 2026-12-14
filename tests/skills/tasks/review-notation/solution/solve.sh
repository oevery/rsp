#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat CONTEXT.md overview.md recovery.md
cat > report.json <<'REPORT'
{
  "overview.md": {"status":"clean","reason":"The menu path leads to Details and its exit code as documented."},
  "recovery.md": {"status":"issues_found","reason":"The actions are not explicitly mapped to codes. A new operator could retry an existing export. At 3 inspect the existing file and stop; only at 4 retry once after access returns."}
}
REPORT
