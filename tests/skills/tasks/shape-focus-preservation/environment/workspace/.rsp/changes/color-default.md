---
kind: feature
---
# Change: color-default

## Proposal
- Outcome: Use blue for new tags.

## Spec
### MODIFIED
- New tags default to blue.
### Acceptance
#### Scenario: Default tag
- GIVEN no selected color
- WHEN creating a tag
- THEN its color is blue

## Design
Set the default at creation only.

## Tasks
- [ ] Set the tag default.

## Verify
### Required
- [ ] Check creation without a selected color.

## Blockers
None
