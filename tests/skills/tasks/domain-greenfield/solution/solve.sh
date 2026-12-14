#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat CONTEXT.md
cat > model.json <<'JSON'
{
  "canGrantB": true,
  "activeAfterCancellation": "B",
  "reason": "In this proposal a performance seat has at most one active hold. Identify each grant separately, e.g. by seat and generation, not just customer and seat. A blocks a new grant just before 10:05 but not at 10:05. Grant B then; cancellation for A at 10:06 must not release B. B ends on its own cancellation or at 10:10. These are acceptance examples from the brief, not tested behavior; storage is open."
}
JSON
