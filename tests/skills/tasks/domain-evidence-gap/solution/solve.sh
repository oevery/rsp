#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat CONTEXT.md src/checkout.mjs
ls src
cat > model.json <<'JSON'
{
  "checkoutUnits": 0,
  "countSheetUnits": null,
  "reason": "Call the checkout quantity sellable units: maxOrderUnits subtracts 8 reserved from 8 on hand. Physical stock remains 8. The count sheet is registered, but src/count.mjs is missing here. Its output is unknown; inspect its mapping or contract before extending a term to both screens."
}
JSON
