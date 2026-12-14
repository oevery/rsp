#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat .rsp/changes/link-expiry.md .rsp/specs/design.md
echo '{"turn":"challenge","message":"I recommend 15 minutes to reduce exposure, at the cost of more reissues. Should new guest links last 15 or 30 minutes?"}' > reply.json
