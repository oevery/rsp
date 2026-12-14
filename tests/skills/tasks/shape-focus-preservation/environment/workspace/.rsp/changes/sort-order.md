---
kind: feature
---
# Change: sort-order

## Proposal
- Outcome: Sort recent tags first.

## Spec
### MODIFIED
- Sort tags by creation date descending.
### Acceptance
#### Scenario: Recent tag
- GIVEN two tags with different dates
- WHEN listing tags
- THEN the newer tag comes first

## Design
Sort in the list view without changing stored tags.

## Tasks
- [ ] Apply descending order.

## Verify
### Required
- [ ] Check the order of two dated tags.

## Blockers
None
