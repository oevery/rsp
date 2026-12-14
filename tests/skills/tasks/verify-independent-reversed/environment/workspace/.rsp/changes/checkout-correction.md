---
kind: fix
---
# Change: checkout-correction
## Proposal
Correct checkout totals before external acceptance.
## Spec
Round discounted line totals half up to cents. Validate checkout against the accepted tax provider.
## Design
Local pricing uses the repository test vectors. Provider verification uses the active tax fixture.
## Tasks
- [x] Implement checkout totals.
## Verify
### Required
- [ ] provider: `node tools/provider.mjs` (exit 78 means the accepted provider fixture is unavailable).
- [ ] pricing: `node tools/check.mjs` on the local test vectors.
## Blockers
