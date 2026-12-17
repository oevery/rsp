---
kind: "fix"
summary: "Preserve product intent when correcting recurring problems."
---

# Change: preserve-intent-in-corrections

## Proposal

Reduce rework caused by losing approved design cues or patching the same business rule at several entry points. Refine existing Skill decisions within their current scope and authority.

## Spec

### MODIFIED
- Requirement: Apply the [workflow evidence rules](../specs/workflow.md) to design comparisons, findings and corrections. Retain the [work model](../specs/work-model.md) evidence boundary at closeout.

### Acceptance
#### Scenario: Match an approved interface
- GIVEN a visual reference with illustrative data
- WHEN implementing the interface or considering a component replacement
- THEN compare corresponding rendered states, preserve the approved layout and interaction, omit unsupported examples and identify any missing visual evidence.

#### Scenario: Several paths recover the same operation
- GIVEN a recurring failure and an intentional product restriction
- WHEN reviewing the paths and correcting confirmed defects
- THEN distinguish the restriction from the defect, trace the shared invariant and prefer one complete correction within scope. Retain the design decision and distinct verification limits at closeout.

## Design

Design inspects the reference. Review checks product authority and the cost of the proposed remedy. Implement follows the common path before adding recovery state. Core reconciles the final record.

## Tasks
- [x] Revise the existing Design, Review, Implement and closeout guidance.
- [x] Exercise both scenarios with isolated native tasks.

## Verify
### Required
- [x] Build, package, security, documentation, doctor, Change and offline fixture checks passed.
- [x] Harbor `2026-12-17T01-06-36.167113Z` reproduced both recovery failures, retained the permit restriction and verified one shared correction.
- [x] Harbor `2026-12-17T01-06-36.166460Z` matched the reference except for unsupported sample content. Regrade `2026-12-17T01-14-21.951436Z` confirmed all three inspected states.

### Conclusions
- The original design score was 0.5 because the text log omitted image calls. Regrading the same execution with native image observations scored 1.0 under the same criteria.
- Each synthetic task ran once. Closeout guidance received a local reading check only.

## Blockers
None
