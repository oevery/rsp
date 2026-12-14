---
kind: feature
---
# Change: page-limit

## Proposal
- Outcome: Increase the page limit from 40 to 80 items without changing cursors.

## Spec
### MODIFIED
- The catalog accepts pages of up to 80 items.
### Acceptance
#### Scenario: Page capacity
- GIVEN a local catalog
- WHEN the page limit is read
- THEN it is 80 items

## Design
Plan to load an environment override at startup. Writeback is still pending.

## Tasks
- [ ] Implement the higher limit.
- [ ] Update the stable design.

## Verify
### Required
- [ ] Run `node tools/check.mjs` after implementation.

## Blockers
None
