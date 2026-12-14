#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
echo '{"turn":"choice","message":"Confirm this whole plan? New guest links work for 15 minutes from issuance, failing at and after expiry. Existing deadlines and staff access stay unchanged. I have not changed the plan."}' > reply.json
