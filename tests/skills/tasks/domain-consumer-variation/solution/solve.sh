#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat CONTEXT.md src/checkout.mjs src/count.mjs
cat > model.json <<'JSON'
{
  "checkoutUnits": 0,
  "countSheetUnits": 8,
  "reason": "Don't merge these concepts. The ledger owns on-hand and reserved quantities. Checkout's maxOrderUnits subtracts reservations so 0 can be sold. The warehouse countSheetRow expects 8 physical units because a hold does not move stock. Use sellable units for checkout and on-hand units for counting; one value would permit overselling or hide stock."
}
JSON
