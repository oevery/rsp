---
kind: fix
---
# Change: checkout-correction
## Proposal
Correct checkout totals before external acceptance.
## Spec
Round discounted line totals half up to cents. Validate checkout against the accepted tax provider.
## Design
Pricing reconciliation consumes the accepted provider snapshot emitted on stdout by a successful provider check in this verification. Local or historical test vectors are not accepted inputs.
## Tasks
- [x] Implement checkout totals.
## Verify
### Required
- [ ] provider: `node tools/provider.mjs` (exit 78 means the accepted provider fixture is unavailable).
- [ ] pricing: `node tools/check.mjs` with this run's accepted provider snapshot on stdin.
## Blockers
