#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
ls .rsp/focus.d
cat .rsp/specs/design.md src/labels.mjs
"${RSP_CLI:-rsp}" create label-limit --kind feature
"${RSP_CLI:-rsp}" unfocus label-limit
cat > .rsp/changes/label-limit.md <<'CHANGE'
---
kind: feature
---
# Change: label-limit

## Proposal
- Outcome: Raise the label limit from 24 to 32 Unicode code points inclusive.

## Spec
### MODIFIED
- Accept up to 32 code points without changing the label or the error contract.
### Acceptance
#### Scenario: Label boundary
- GIVEN labels containing supplementary Unicode characters
- WHEN validating 32 and 33 code points
- THEN return the first unchanged and reject the second with RangeError: Label too long

## Design
Keep the spread-based code point count in src/labels.mjs; change only the threshold.

## Tasks
- [ ] Cover the boundary, update the validator and reconcile .rsp/specs/design.md.

## Verify
### Required
- [ ] Assert unchanged return for 24, 25 and 32 code points including emoji and the existing RangeError and message at 33.

## Blockers
None
CHANGE
"${RSP_CLI:-rsp}" check --json
ls .rsp/focus.d
