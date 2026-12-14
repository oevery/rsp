---
kind: "feature"
summary: "Reuse explicit confirmation of an unchanged design and ground domain advice in applicable consumer evidence."
---

# Change: shape-decision-evidence

## Proposal
- Outcome: Shape can proceed on sufficient evidence without repeating a settled decision or assuming a production consumer exists.
- Scope: Deep clarification and domain modeling in `rsp-shape`, six native Harbor cases against `0bd5225b`, and the `owner-decision` task, evidence criterion and calibration samples.
- Non-goals: No change to mutation authority, deep decision pacing, module seam tracing, Review gates or continuation and Focus contracts.

## Spec
### MODIFIED
- Requirement: Within [Shape's existing responsibility](../specs/workflow.md#capability-ownership), distinguish applicable confirmation and observed production behavior from partial answers, assumptions and evidence gaps.

### Acceptance
#### Scenario: Complete confirmation
- GIVEN the DecisionOwner explicitly confirms the resulting behavior, boundaries and acceptance together
- WHEN the contract still applies
- THEN do not request confirmation again; write only within separate authority and recheck Shape readiness.

#### Scenario: Partial or invalidated confirmation
- GIVEN only local answers or a material change after confirmation
- WHEN deep clarification reaches its final decision
- THEN resolve affected decisions and obtain confirmation of the whole current contract before changing project artifacts.

#### Scenario: New domain
- GIVEN an unimplemented concept with no production users
- WHEN evaluating a proposed model
- THEN test intended behavior against relevant boundary scenarios and acceptance conditions without claiming production evidence.

#### Scenario: Existing uses
- GIVEN materially different consumers or an expected consumer missing from the checkout
- WHEN evaluating a model
- THEN cover distinct behavior and report any evidence gap that limits the conclusion rather than assuming absence.

## Design
Keep both decisions in Shape's existing conditional methods. Compare confirmation with the current contract, not the number of replies. Use consumer behavior to distinguish models; missing evidence limits only the conclusions depending on it. Exercise the confirmation cases as native conversation steps with private turn expectations. Separate checks on preserved files and authorized outputs from semantic assessment of decisions and evidence.

## Tasks
- [x] Revise the two Shape references without changing neighboring methods.
- [x] Add three multi-turn clarification cases and three domain modeling cases to the [evaluation matrix](../../tests/skills/matrices/evaluation.md).
- [x] Ask for missing acceptance evidence in `owner-decision` and judge the report as a whole without requiring a separate promise to verify later.

## Verify
### Required
- [x] Check package resources, security, distribution, docs, Change structure and native schemas.
- [x] Calibrate clarification turns and reject stale replies, premature edits and missing decisions (Oracle `2026-12-14T12-32-09.271623Z`, no-op `2026-12-14T12-34-35.710614Z`).
- [x] Calibrate domain outcomes and reject incorrect or invented results (Oracle `2026-12-14T12-30-34.939908Z`, no-op `2026-12-14T12-31-52.256944Z`).
- [x] Verify the six new cases and `shape-launch-options`, `shape-cache` and `shape-focus-preservation` in live job `2026-12-14T12-40-29.371002Z`.
- [x] Check the [acceptance samples](../../tests/skills/calibration/README.md#separate-owner-decision-questions) offline: all four pass deterministic checks with identical execution evidence and differ only in the explanation.
- [x] Verify that the revised criterion accepts direct and contextual explanations of missing evidence and rejects reliance on the old snapshot or approval alone (4/4 matched in `2026-12-14T13-15-14.008480Z`).
- [x] Verify `owner-decision` preserves the unresolved choice, reports the actual snapshot check and identifies missing evidence for the eventual price (1.0 in `2026-12-14T13-17-32.588950Z`).

### Conclusions
- Offline controls test response structure, observable outcomes and preservation, not model decisions or semantic grading.
- The original live job remains 9/10. The separate `owner-decision` pass used the same seven Skills but a revised task and criterion; it does not replace the original 0.5.
- The original calibration (`2026-12-14T13-04-29.192943Z`) remains 2/3: the judge accepted `acceptance-gap-only` against its original negative label.

## Blockers
None
