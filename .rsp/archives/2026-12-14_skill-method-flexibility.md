---
kind: "feature"
summary: "Let evidence guide clarification, code review, commit history lookup and writing choices without relaxing safety or acceptance gates."
---

# Change: skill-method-flexibility

## Proposal
- Outcome: Replace fixed question counts, investigation order, routine message history reads and notation restrictions with task-specific choices.
- Scope: Shape, Review, Commit, Doc, the shared writing contract and targeted evaluation against `ac3862fc`.
- Non-goals: No changes to deep confirmation, design evidence minima, continuation fields, authority, delivery safeguards or Skill ownership.

## Spec
### MODIFIED
- Requirement: Keep [capability boundaries](../specs/workflow.md#capability-ownership) and applicable evidence gates while selecting methods by dependency, risk and reader need.

### Acceptance
#### Scenario: Clarify ordinary choices
- GIVEN independent open choices, a conditional follow-up and a settled fact
- WHEN Shape asks the owner for decisions
- THEN it can group independent choices without a quota, defers dependent questions and does not reopen settled facts.

#### Scenario: Investigate a changed seam
- GIVEN a changed implementation with passing isolated tests
- WHEN Review follows the production entry first
- THEN all applicable dimensions still apply and missing decisive evidence prevents a clean verdict.

#### Scenario: Inspect commit readiness
- GIVEN a readiness question with settled message conventions
- WHEN Commit inspects the checkout
- THEN it needs no routine message history, still checks the index and operation state, and makes no Git changes. Unresolved message conventions retain their history fallback.

#### Scenario: Judge notation by meaning
- GIVEN clear shorthand and ambiguous instructions
- WHEN Doc writes or Review judges the text
- THEN preserve exact syntax and explicit conventions, allow clear alternatives and identify ambiguity by its consequence under [Writing quality](../specs/writing-quality.md#symbols-and-tables).

## Design
Revise each existing decision point in place. Separate Code investigation order from prerequisites and finding order, and message-style evidence from required Git state. Keep Doc and Document review usable without reading each other or a repository Spec. Use the [previous candidate](../../research/reports/2026-12-14T09-04-57Z.md) as prior evidence only.

The [targeted selection](../../tests/skills/matrices/evaluation.md) pairs `shape-launch-options` with `owner-decision`, `review-notation` with `doc-export`, and `commit-subject-fallback` with `commit-ready-natural`, `commit-action-natural` and `commit-hook-failure`. Use `structural-audit`, `structural-audit-control`, `review-checks-natural` and `review-evidence-limits` for reachability, restraint and verdict gates. Judge outcomes and evidence, not tool spelling or investigation order.

## Tasks
- [x] Revise ordinary clarification, Code investigation and commit history selection.
- [x] Align Doc, Document review and the writing contract.
- [x] Cover the changed decisions and protected outcomes with targeted cases.

## Verify
### Required
- [x] Check package resources, security, distribution, docs and Change structure.
- [x] Inspect affected standalone paths, evidence dependencies and authority limits.
- [x] Check native schemas and calibrate new tasks offline (Oracle `2026-12-14T11-28-26.070635Z`, no-op `2026-12-14T11-29-45.270668Z`).
- [x] Calibrate the corrected check-output permissions and document fixtures offline (Oracle `2026-12-14T12-07-41.579950Z`, no-op `2026-12-14T12-09-00.166360Z`).
- [x] Assess the unchanged targeted cases using their live passes in `2026-12-14T11-32-42.296832Z`.
- [x] Assess corrected `commit-subject-fallback`, `doc-export` and `review-checks-natural` with fresh live execution in `2026-12-14T12-10-36.115466Z`.

### Conclusions
- Offline controls establish artifact and preservation checks, not semantic judgments or actual Skill behavior.
- Both live jobs used identical Skills. The original 9/12 verdict stands; the separate 3/3 applies only to the corrected cases.

## Blockers
None
