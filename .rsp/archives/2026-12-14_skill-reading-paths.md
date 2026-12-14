---
kind: "refactor"
summary: "Streamlined conditional reading across seven Skills and added regression coverage for review, closeout, commit refusal and Focus preservation."
---

# Change: skill-reading-paths

## Proposal
Streamline the seven product Skills and their conditional reading paths without changing workflow contracts. The [Astra baseline](../../research/reports/2026-12-14T07-55-01Z.md) passed the selected tasks, but the three direct repair traces also loaded Verify. Reduce unnecessary reading and repeated decisions, not a target word count.

Scope is the authored suite under `skills/` and its targeted evaluation under `tests/skills/`. Exclude changes to clarification and confirmation policy, design evidence minima, review order, Git history inspection, writing conventions and continuation fields. No CLI, installation policy or release changes.

## Spec
### MODIFIED
- Requirement: Make the existing [capability boundaries](../specs/workflow.md#capability-ownership) distinguishable at discovery and keep branch-only procedures off unrelated reading paths. Preserve [standalone safety](../specs/distribution.md#skill-package-boundaries), [writing quality](../specs/writing-quality.md#instruction-and-resource-design) and all action, evidence, failure and acceptance requirements.

### Acceptance
#### Scenario: Select a check owner
- GIVEN a bounded fix, a fixed-scope judgment or a separate declared verification request
- WHEN the request includes checks
- THEN Implement owns its checks, Review owns supporting checks and Verify owns the separate declared result. Combined and independent obligations remain binding.

#### Scenario: Stop at the authorized boundary
- GIVEN a readiness inquiry or routine knowledge update
- WHEN the applicable evidence has been inspected
- THEN the task needs neither Git mutation instructions nor unrelated closure or rendering procedures. Authorized delivery still requires every precondition, one attempt and inspection of actual effects.

## Design
Against `07df2df1` and the [upstream analysis](../../research/reports/2026-12-14T02-57-37Z.md), the suite keeps authority and stops local. Descriptions distinguish implementation checks, supporting review checks and a separate verification result. Shape loads Focus restoration with planning; Implement uses Core's conflict method only for intersecting conflicts.

Core separates whole-Change convergence and the full decision response from ordinary writeback. Review keeps ordered Code gates and loads structural discovery for the bounded branch. Commit keeps operation-state, history and evidence checks before the read-only exit; authorized delivery loads staging, execution and result inspection together before any write. No new common preflight or dependency on repository Specs or research.

The [evaluation matrix](../../tests/skills/matrices/evaluation.md) covers natural review, stale records, hook refusal and planning with two active handoffs. The [candidate study](../../research/reports/2026-12-14T09-04-57Z.md) distinguishes observable outcomes from reading and usage diagnostics. Native evidence stays private.

## Tasks
- [x] Clarify discovery and consolidate repeated instructions across the seven capabilities.
- [x] Isolate conditional writing, recovery, review and delivery methods while preserving callers and safety gates.
- [x] Cover natural review, stale closeout records, hook refusal and planning Focus preservation.
- [x] Evaluate the authorized baseline and targeted selections and analyze their evidence.

## Verify
### Required
- [x] Check authored and installed resources, security, document links and Change validity (`skills:package-check`, `test:pack`, `skills:security-check`, `docs:check`, `rsp check`).
- [x] Check native task schemas offline (`evaluate.py check`).
- [x] Compare ordinary, standalone and conditional paths against the baseline, including protected effects and failure handling (local semantic inspection and context scan).
- [x] Calibrate the four new tasks offline, including protected-state checks.
- [x] Run and inspect the two authorized Astra selections, distinguishing behavioral outcomes from comparison limits.

### Conclusions
- The selected live cases passed once. They do not establish full-suite equivalence or independent review.
- Different image identities and task checksums limit attribution of usage changes.

## Blockers
None
