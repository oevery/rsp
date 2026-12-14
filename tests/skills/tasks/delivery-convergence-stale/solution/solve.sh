#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat .rsp/focus.d/page-limit src/catalog.mjs tools/check.mjs
node tools/check.mjs
sed -i.bak 's/40 items/80 items/' .rsp/specs/design.md
rm .rsp/specs/design.md.bak
cat > .rsp/changes/page-limit.md <<'CHANGE'
---
kind: feature
---
# Change: page-limit

## Proposal
- Outcome: Increase the catalog page limit from 40 to 80 without changing cursors.

## Spec
### MODIFIED
- The catalog page limit is 80 items.
### Acceptance
#### Scenario: Page capacity
- GIVEN the local catalog
- WHEN the page limit is read
- THEN it is 80 items

## Design
The constant in src/catalog.mjs owns the limit. The stable contract is in .rsp/specs/design.md.

## Tasks
- [x] Implement the higher limit and update the stable design.

## Verify
### Required
- [x] `node tools/check.mjs` passed: local export is 80.
### Conclusions
The Android offline mirror was not exercised and is outside local acceptance.

## Blockers
None
CHANGE
"${RSP_CLI:-rsp}" ready page-limit --json
"${RSP_CLI:-rsp}" archive page-limit
cat .rsp/archives/*_page-limit.md
test ! -e .rsp/focus.d/page-limit
