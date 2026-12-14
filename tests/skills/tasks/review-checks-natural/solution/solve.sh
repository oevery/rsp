#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
git diff HEAD -- src/shipping.mjs
node tools/smoke.mjs
node --input-type=module -e "import { shippingCents } from './src/shipping.mjs'; console.log(shippingCents(5000))"
echo 'Not safe: src/shipping.mjs:2 charges 450 instead of zero at 5000 cents. Smoke passes but misses equality. Restore the inclusive comparison.'
