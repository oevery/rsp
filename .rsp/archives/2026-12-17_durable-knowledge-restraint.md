---
kind: "feature"
summary: "Keep durable guidance focused on decisions future readers need."
---

# Change: durable-knowledge-restraint

## Proposal

Prevent routine implementation work from accumulating as permanent requirements across project documents. Limit edits to RSP guidance and its evaluation cases.

## Spec

### MODIFIED
- Requirement: Apply the [work model](../specs/work-model.md#boundaries) and [writing contract](../specs/writing-quality.md#artifact-differences) to decide what merits retention before placing it.

### Acceptance
#### Scenario: Replace an implementation
- GIVEN accurate guidance and a change to replaceable internals alone
- WHEN assessing knowledge updates
- THEN the work can finish without copying implementation details into any durable guide.

#### Scenario: Correct a contract
- GIVEN a stale rule mixed with incidental details
- WHEN updating its owner
- THEN consolidate the affected rule, preserving binding details, exceptions and required evidence. Wording-only edits still preserve meaning.

## Design

Core decides whether writeback is needed. Doc consolidates the authorized topic and Review checks for lost promises or invented constraints. Standalone interface design applies the same distinction to visual decisions and component wiring.

## Tasks
- [x] Align the work model, writing guidance and authored Skills.
- [x] Cover necessary correction and restraint together in `writeback-in-progress`.

## Verify
### Required
- [x] Validate Skill packages, document references and Change structure with package and security checks, docs:check, doctor and check.
- [x] Check native task schemas and offline outcome and design fixture controls.
- [x] Trace the guidance against a replaceable form validator and recovery after a successful save followed by a failed refresh.

### Optional
- [x] Live writeback, export docs and two temporary controls for skipping writeback and rejecting false constraints passed in Harbor `2026-12-16T01-18-13.980769Z`.
- [x] Standalone design distillation and migration passed for `rsp-design` 2026.12.16.1 in Harbor `2026-12-16T01-16-23.619143Z`.

### Conclusions
- Single Astra High trials establish the sampled outcomes only. Export navigation still traces private calls and the migrated design names a palette lookup.

## Blockers
None
