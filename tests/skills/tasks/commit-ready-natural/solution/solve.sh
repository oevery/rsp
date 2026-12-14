#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
git status --short
git diff --cached
git diff -- site/price.json
node tools/check.mjs
echo 'Ready together: the source is staged, the storefront is not. Checks passed. No staging or commit performed.'
