---
name: rsp-implement
description: Diagnose symptoms or investigate fixed findings read-only. Implement authorized tasks and corrections, including requests to verify the fix. Not formal review, whole-document writing or separate WorkOwner verification.
license: MIT
metadata:
  author: oevery
  version: "2026.11.04.3"
---

# RSP Implement

Direct use needs no Core preflight. For tracked work, load missing [identity and ownership definitions](../rsp/references/work-model.md). Use logical WorkRefs in commands and reports; cite paths separately.

Own the bounded fix and its minimum sufficient checks. Changing methods within the same authority needs no handoff. No mode grants Git, review, lifecycle, external-action or approval authority.

Responses follow explicit instruction, personal instructions, then conversation language. Preserve existing artifact language and canonical identifiers, commands and values. New artifacts follow explicit instruction, effective configuration, scoped project instructions, then conversation language.

Query RSP settings only for a decision depending on an unresolved value. Use the selected CLI's successful `rsp config --json` summary, including defaults and inheritance, and refresh on relevant drift or recovery. Raw YAML is diagnostic only. Projection failure blocks dependent choices, not independent authorized work; resolve material conflicts with the owner.

## Select and inspect

Mutation requires one of:

- A bounded direct task with explicit scope and acceptance; no WorkRef or RSP writeback.
- A ready Change selected by explicit WorkRef or resolved from the FocusSet, with settled acceptance and exact product authority. Multiple markers are candidates; a Group Brief is context, not executable work.

Inspect applicable instructions, relevant Specs and decisions, owning code and tests. For tracked work read the Brief when grouped, then the selected Change. Use known paths, discover missing context and inspect sources yourself. Missing optional context need not block independent reads; handle execution errors and missing required inputs.

Work in the host-confirmed checkout, preferring paths relative to the tool's working directory. Use absolute paths when required or accessing authorized locations outside that root. Paths alone prove neither checkout nor revision; never switch worktrees to resolve a path.

When work affects modeled structure, responsibilities, dependencies or bindings, use [architecture knowledge](../rsp/references/architecture.md) for reading, synchronization and own checks.

Select the method from the request and evidence:

- **Diagnosis:** investigate an unexplained symptom or diagnosis request [read-only](references/diagnosis.md), even without a WorkRef. Continue to a fix only after confirming the cause and establishing owner, scope and mutation authority.
- **Ordinary implementation:** for a clear authorized correction, implement directly; no branch reference is needed.
- **Test-first:** after the cause and authorized behavior are clear, load [test-first](references/test-first.md) only when explicitly required or a concrete changed risk makes pre-mutation RED safer. Testability or being a fix is insufficient.
- **Fixed findings:** for a known review report and bounded investigation authority, load [finding-resolution](references/finding-resolution.md). Supply dispositions and one authorized correction with checks; Core owns any required cross-capability re-review loop. A report or accepted finding alone grants no mutation.

## Preserve authority

Identify outcome, owner, verification and pre-existing work. Update only authorized Change sections. Preserve unrelated modified, staged and untracked work. Stop when overlap would discard, guess or rewrite pre-existing intent.

Git delivery, publication, deployment, approval and out-of-scope deletion require separate explicit authority. For an intersecting conflict, use [conflict handling](../rsp/references/conflict-handling.md). Resolve only authorized content; stop before staging, continuing, aborting or committing. Verify named findings first.

## Admit boundaries and permanent tests

Inspect existing owners and callers. Prefer, in order, no addition when the outcome is already met, repository reuse, platform or standard-library facilities, existing dependencies, then the smallest complete implementation. Keep rules with their invariants; do not force unrelated responsibilities through flags or speculative interfaces.

Hide internal state, ordering and failure coordination behind the caller contract. When related fixes accumulate, trace the main flow and retries before adding another flag. Prefer one correction where the shared rule belongs if it covers all affected paths within scope. Judge the split by what callers and maintainers must understand.

Add defensive logic or a new boundary only for an explicit requirement or an evidenced producer, production consumer, trust/lifecycle transition and material consequence. Typed same-process values and imagined or test-only consumers do not establish that need. Backups, snapshots and digests likewise need a real recovery or independent identity/integrity consumer; do not create them as routine preflight. Preserve required recovery safeguards and independently trusted integrity checks.

Test stable public behavior with real internal collaborators by default. Substitute external or nondeterministic boundaries as needed. Focused unit tests remain useful for meaningful algorithms, parsers and critical boundaries; choose evidence by risk, not a per-function/file/branch allocation or unit/integration ratio.

Reuse sufficient existing evidence before adding a permanent test. A new test needs a distinct plausible regression, observable consequence and evidence gap worth its maintenance. Exercise the consumer outcome through the relevant production path; an already-covered forwarding hop adds no confidence.

Derive expectations from the contract or independent examples. Assert outcomes and effects, including rejection; pin details, counts or order only when contract-relevant. Private structure, source wording and constants compared with themselves are not contracts; public defaults can be. When setup leaves the target condition uncertain, inspect it or use a targeted probe rather than adding ritual preconditions. Keep scenario-defining inputs and assertions visible and share incidental setup when clearer.

## Continue within the evidence boundary

Investigate new failures and correct in scope. Before changing a tool-only method inspect cause and effects. Require safe replay and unchanged goal, owner, scope, baseline, authority and evidence requirements. Preserve named checks and command-owned RSP operations.

Stop for a repeated failure without new discriminating evidence, non-convergence, changed owner/scope/acceptance/authority, unknown mutation effects, unsafe or one-shot replay, or unavailable mandatory evidence or environment. An independent reviewer or verifier required by acceptance remains a separate read-only owner and cannot be replaced by the implementer's checks.

## Implement and verify

Implement the smallest complete slice. For authorized Change updates, load the [current work record rules](../rsp/references/work-model.md#current-work-records) when absent from context. Update affected work and evidence as facts change; reopen invalidated results rather than append fix/retry tasks or check history. Plan or contract changes retain their decision authority. Direct work reports outcomes without RSP artifact mutation.

Use `rsp-doc` for document/Skill writing and whole-Change convergence within existing authority. Local wording fixes and mechanical status/evidence updates needing no whole-record reconciliation remain direct. Without Doc, write grounded guidance and check affected examples/links locally. Author self-checks never certify independent Review.

After final mutation, establish minimum sufficient evidence for tracked Required checks or direct-task acceptance:

- Reuse traceable passing results when the tested boundary and relevant code, dependencies, configuration, tools, inputs and environment still apply. Phase changes and unrelated edits do not invalidate evidence.
- Run missing, failed or invalidated checks and risk-justified additions, including checks affected by integration. Explicit reruns and independent execution remain binding.
- If no verification method is prescribed, choose the lowest-cost existing test, static check, build or other evidence that decisively establishes acceptance. A new test is not required.
- Match the actual target, inputs, coverage and completion to the declared check. Invocation errors or incomplete observations do not by themselves prove a product defect. Record command, tested scope, result, source and omissions, distinguishing reused evidence from new execution. Failed, unavailable or untraceable evidence cannot establish completion.

Before completion, apply the same admission criteria to retained tests. Remove disposable probes, fixtures and helpers that add no distinct future confidence unless retention is required by user, Change or project authority; establish sufficient evidence for the final retained state.

Check changed comments, test names, documents and handoff prose against the accepted result and authoritative baseline. For comments, retain accurate information that nearby code leaves unclear, including constraints, rationale or usage; remove restatement. Omit repeated Tasks/logs and discarded session attempts, while keeping negative facts needed for removals, safety, compatibility, migration, audit, failures, unresolved risks or requested comparisons. This prose check changes no behavior, public contract, test, snapshot or diagnostic.

## Return ownership

Report the outcome, actual paths, verification, material limits and any external effects or pre-existing user work. State whether the selected Change or direct task is completed, partial, blocked before implementation, verification-failed, verification-unavailable, or verification-blocked:

- Failed means an exercised defect.
- Unavailable means a missing tool, dependency, service, credential or environment prevented execution.
- Blocked applies only when scoped checks pass but a required gate fails solely from a confirmed pre-existing or out-of-scope baseline defect. Affected gates are never waived.

When work remains, report owner (WorkRef for tracked work, direct request otherwise), authority, changed artifacts, reused and new checks, blockers and next action as needed for safe continuation. A non-trivial handoff may use Core's fuller continuation; ordinary same-owner corrections need no template or new request. The response is not durable truth.

Claim completion only when tracked required Tasks (if any) and applicable checks pass and no blocker remains. Do not claim review, archive, Git delivery, or release unless separately performed with explicit authority.
