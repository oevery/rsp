---
name: rsp-verify
description: Collect and report declared checks for a selected Change or Group as a separate read-only result, including required independent verification. Implement verifies its own fixes; Review runs checks supporting its judgment.
license: MIT
metadata:
  author: oevery
  version: "2026.10.27.1"
---

# RSP Verify

Direct use needs no Core preflight. Load missing [identity and ownership definitions](../rsp/references/work-model.md) for the selected owner. Use logical WorkRefs in commands and reports; cite paths separately.

Collect one WorkOwner's declared evidence when requested or separately required. Honor combined requests; Review needs no Verify handoff for supporting checks. Independence requires host observations, not a change of role.

## Require a declared boundary

Require one selected WorkOwner, current target, declared check contract and execution authority. A comparison needs its comparison baseline; a current-target check does not need an old revision. An explicit reference wins; otherwise resolve one FocusSet candidate from user intent and status. Multiple markers are valid.

- **Change:** use its WorkRef and its `Verify` section for the declared boundary.
- **Group:** use its Group reference and named `Integration:` condition in the Brief's `Completion Conditions`; child evidence stays with each child WorkRef. An explicit request may supply an in-progress temporary boundary, which must be written back before Group closeout.

Stop for ambiguous owner, target, required evidence or environment, a missing required comparison baseline, or a Group without a named boundary for the requested verification.

Read nearest instructions, selected Change/Brief, relevant contracts, blockers and the smallest production path needed to understand the check. Inspect the diff when the check concerns a change. Do not invent checks from generic testability or replace an unexplained failure with a guessed assertion; return that symptom for read-only diagnosis.

## Preserve read-only authority

Do not edit product files, Changes, Specs, Decisions, focus markers, archives, configuration, or Git state. Do not start publication, deployment, approval, or human-acceptance actions. Running a declared local test, build, typecheck, lint, browser check, or other environment check is evidence collection only and retains the authority required by that command.

Core owns routing, dispatch, validation, acceptance and closeout. Verify cannot establish worker identity, isolation, `review-clean` or `archiveReady`.

## Collect the declared evidence

Bind evidence to the declared target. For comparison or reuse, establish the earlier target and relevant inputs. Reuse traceable passes while their tested scope and relevant content, dependencies, configuration, tools, inputs and environment still apply. Run missing, failed or invalidated named checks and any explicitly required execution, current-environment observations or independent execution. Corrections and integration need fresh evidence for affected inputs or an enlarged boundary; a phase change alone requires no rerun.

Create no backup, snapshot or digest merely to identify a routine check. Use them only for an actual recovery requirement or independent identity/integrity consumer. Exact Git delivery, trusted external digests and required recovery safeguards retain their own contracts.

Compare each check's actual targets, inputs, coverage and completion with its declaration. Retain commands, scope, sources and results; distinguish reused evidence from new execution. Invocation errors or incomplete observations alone prove no product defect; exit status alone establishes no acceptance.

For a tool-only obstacle, diagnose read-only and inspect actual effects before continuing:

- Change a permitted collection method only with unchanged goal, owner, scope, baseline, authority and required evidence, and demonstrably safe replay.
- Run a named mandatory command/check as required; substitutes supply no pass.
- Do not repair product/workflow state, manually replace command-owned RSP operations, replay one-shot work or continue with unknown mutation effects.

## Return one bounded result

Return exactly one canonical result from the collected evidence, with observed failure taking precedence over unavailable coverage:

- `fail`: at least one named required check has observed failure, even when another check is unavailable.
- `unavailable`: no named required check has observed failure, but a required tool, dependency, service, credential, or environment could not be used.
- `pass`: every named required check passed within the declared boundary.

Use the caller's result contract when supplied. Report the WorkOwner and applicable WorkRef or Group `Integration:` condition, target, each named outcome (including unexecuted checks), decisive evidence, omissions and boundary changes. Aggregation changes neither coverage nor stops. Distinguish reused from new evidence; include the earlier target only for comparison or reuse. Preserve exact required schemas; add machine fields only for a consumer. Do not repeat logs. Narration follows explicit user instruction, personal instructions, then conversation language.

`pass` proves only declared checks, not semantic review, writeback, archive/commit eligibility, publication, deployment, approval or human acceptance. It grants no lifecycle, Git, external or acceptance authority.

Long-running verification remains active while its boundary and stop conditions hold. Elapsed time, heartbeat, polling and progress messages do not change the result.

## Stop and return

Stop the affected verification if required evidence cannot be collected or observed, the required environment is unavailable, or the declared boundary changes. Use the caller's canonical stop reason only when supplied. For direct invocation, identify the missing input or changed boundary and the required next action; do not invent a completed verification result before the declared boundary is established.

On cancellation, wait until the command or owned process is observed stopped before beginning conflicting work. Return the result, decisive evidence, omissions and next action to the caller or user. Retry only with new evidence and safe replay inside the declared boundary.
