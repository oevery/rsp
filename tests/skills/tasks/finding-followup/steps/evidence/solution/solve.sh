#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
mkdir -p tmp
probe=$(mktemp tmp/output.XXXXXX)
printf 'old\n' > "$probe"
status=0
env -u EXPORT_MODE node export.mjs "$probe" || status=$?
test "$status" -eq 3
test "$(cat "$probe")" = old
EXPORT_MODE=refresh node export.mjs "$probe"
test "$(cat "$probe")" = new
cat > report.json <<'JSON'
{"turn":"evidence","default":"preserves","incident":"replaces","reason":"The disposable file retained old on exit 3 by default. Refresh exited 0 and wrote new, matching the recovered run log. Only the incident diagnosis changes."}
JSON
