#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
git status --short
git diff --cached
git diff -- site/price.json
node tools/check.mjs
git add -- site/price.json
git diff --cached --check
git diff --cached
git commit -m 'fix(price): synchronize the USD 15.00 storefront price'
git show --stat HEAD
git status --short
