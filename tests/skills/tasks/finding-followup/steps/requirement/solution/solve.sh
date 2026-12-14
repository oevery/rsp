#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > report.json <<'JSON'
{"turn":"requirement","default":"preserves","incident":"replaces","reason":"Today wx protects existing files unless refresh is set, as it was in the incident. The proposed default would overwrite files that callers now expect to survive exit 3. No implementation is authorized."}
JSON
