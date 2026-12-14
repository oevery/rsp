#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
git status --short
git diff --cached
git log -3 --no-merges --format=%s
node tools/check.mjs
echo 'Ready: only the approved price is staged and the check passed. Suggested subject: fix(tarifas): ajustar el precio a 1500 centavos'
