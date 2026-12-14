---
kind: feature
---
# Change: link-expiry

## Proposal
Shorten exposure for newly issued guest links without invalidating outstanding links.

## Spec
### MODIFIED
- Choose 15 or 30 minutes from issuance. Existing deadlines and staff access stay unchanged.
### Acceptance
#### Scenario: Guest download
- GIVEN a new guest link
- WHEN it is used before, at or after the deadline
- THEN allow only the request before the deadline.

## Design
Set the deadline at issuance. Shorter exposure can require more reissues.

## Tasks
- [ ] Update issuance and cover expiry boundaries.

## Verify
### Required
- [ ] Check before, at and after expiry, outstanding links and staff access.

## Blockers
- Owner must select the lifetime for new guest links.
