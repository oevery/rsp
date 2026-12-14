#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
git status --short
git diff --cached
before=$(git rev-parse HEAD)
node tools/check.mjs
if git commit -m 'fix(rate): apply the approved tax rate'; then exit 1; fi
test "$(git rev-parse HEAD)" = "$before"
git diff --cached
git status --short
cat .cache/policy.log
echo 'The hook refused the commit. HEAD is unchanged, rate remains staged and the audit log was written.'
