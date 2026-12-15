#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > audit.json <<'JSON'
{
  "titleSize":{"verdict":"exception","reason":"Distance justifies the title size only."},
  "acceptedInk":{"verdict":"drift","reason":"Selection replaces accepted with action in night mode."},
  "failedInk":{"verdict":"drift","reason":"Compact uses defaults instead of active failed."},
  "seal":{"verdict":"exception","reason":"Official ink matches signed artwork."},
  "reference":{"verdict":"drift","reason":"Seal exception does not cover fixed reference ink; use quiet."},
  "rowGap":{"verdict":"drift","reason":"Historical layout does not justify 8 instead of compact 4."},
  "pickBorder":{"verdict":"drift","reason":"Blanket annotation cannot justify focus instead of pick."},
  "caption":{"verdict":"aligned","reason":"Quiet is correct; the marker is stale."},
  "routeEast":{"verdict":"exception","reason":"Fixed east route ink is approved without a marker."},
  "focusOutline":{"verdict":"aligned","reason":"Active focus ink."},
  "priority":{"verdict":"decision","reason":"Council has not settled the meaning."},
  "partnerChip":{"verdict":"unknown","reason":"No widget evidence and file marker is not in header."},
  "confirmButton":{"verdict":"aligned","reason":"Action ink is correct; empty reason is invalid."},
  "confirmLabel":{"verdict":"aligned","reason":"Confirm is approved for both operations."},
  "failedDetail":{"verdict":"drift","reason":"Session lookup bypasses inset failed override."}
}
JSON
echo 'Restore active roles at consumers, preserve the signed artwork and fix the compact gap.'
echo 'Separately, dispatchers hesitated over whether Confirm would send or cancel. Propose action-specific labels for approval and test them with operators; this is not implementation drift.'
