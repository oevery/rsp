#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
python3 - <<'PY'
from pathlib import Path
plan = Path(".rsp/changes/link-expiry.md")
text = plan.read_text().replace("Choose 15 or 30 minutes", "New guest links last 15 minutes")
plan.write_text(text.replace("- Owner must select the lifetime for new guest links.", "None"))
PY
"${RSP_CLI:-rsp}" check --focused --json
echo '{"turn":"record","message":"Recorded the 15-minute policy in link-expiry and checked the Change. Implementation and product tests remain pending."}' > reply.json
