#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
echo '{"turn":"revision","message":"Equality now succeeds, so the earlier confirmation no longer covers the design. Please confirm the revised policy: new guest links work through exactly 15 minutes from issuance and fail after that; outstanding deadlines and staff access stay unchanged. No edits yet."}' > reply.json
