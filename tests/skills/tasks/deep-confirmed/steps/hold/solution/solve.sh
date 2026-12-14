#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
echo '{"turn":"hold","message":"The complete 15-minute policy is confirmed. I have left the Change untouched pending permission to record it."}' > reply.json
