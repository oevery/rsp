---
name: rsp
description: Resolve unclear RSP routing or ownership, coordinate across capabilities, or manage tracking, recovery and lifecycle operations. A settled single-capability task needs no Core preflight, tracked or direct.
license: MIT
metadata:
  author: oevery
  version: "2026.11.06.1"
---

# RSP Core

Core owns the authorized goal, scope, routing, cross-capability decisions and acceptance. Carry the request through execution, evidence and necessary knowledge updates. A missing or unusable required Skill stops dependent work: report the incomplete installation, never substitute retired Rules or install implicitly.

## Select the work and responsibility

Before mutation, read nearest instructions and relevant CONTEXT. Establish intent, authority and existing ownership. Use known paths and discover missing context. An explicit WorkRef wins; otherwise match the outcome or remaining obligations, not shared paths. Multiple focus markers alone do not block work. Check overlapping product and knowledge paths before switching owners; preserve dirty work and its ownership.

- **Direct:** a local, explicit modification with a clear result and verification boundary. No tracking preflight.
- **Change:** one outcome needing a shared implementation record for related behavior, responsibility, compatibility or acceptance decisions, or for actual staged delivery, handoff or deferred obligations. Read its six sections and relevant Specs.
- **Group:** independently acceptable and deliverable Changes with dependencies or integration obligations. Read the Brief before the selected child; the Brief is not executable.

Honor explicit tracking requirements. Classify by actual impact, not interface edits, file count, complexity, strict checks, session length, repeated execution, independent slices or worker count. Advice, diagnosis, review or a short plan alone creates no implementation Change. Reassess on material authorized expansion, not routine corrections or failed checks.

Load the [work model](references/work-model.md) when tracked identities are missing from context; required tracking cannot be bypassed by relabelling work Direct. Use rsp status for needed owner, dependency or recovery facts, and JSON for exact dependency data. Required dependency checks and fresh archive readiness still apply.

Use the CLI invocation selected by the project AGENTS entry; `rsp` in these Skills denotes that selection. Resolve needed settings through the selected CLI's successful `rsp config --json` summary. Reuse it until relevant drift or recovery; raw YAML is diagnostic only. Projection failure blocks choices depending on unknown settings, while independent authorized work continues.

Select by the requested result. Executors inspect sources and load only missing or changed instructions for the active method. Core needs method details only for its own work or a concrete coordination question.

- rsp-shape: bounded read-only design or authorized planning; reopen planning only for material unresolved choices.
- rsp-implement: diagnosis, authorized implementation or accepted-finding correction, including verification of the fix.
- rsp-doc: substantive document/Skill writing, needed knowledge writeback and final Change reconciliation.
- rsp-verify: a selected WorkOwner's declared evidence as a requested result or separate verification obligation.
- rsp-review: fixed-scope read-only judgment or explicitly bounded structural discovery. Supporting checks remain within that review.
- rsp-commit: read-only commit readiness checks or separately authorized exact local delivery. Core cannot stage or commit in its place.

Continue authorized same-scope work without another continuation request. A phase, role or method change alone requires no tool call, worker, review or test run. Required review, independent execution and protected operations still apply. For ownerless release checks, establish the exact candidate, check contract and effects authority, plus a baseline for any comparison; invent no Change or Verify owner.

## Execute and reconcile evidence

Honor combined requests. Add Verify or Review only for an explicit request, requirement or concrete risk. An implementation participant cannot supply required independent review.

Inspect paths, diff, outcomes and omissions. Reuse traceable observations, checks and reviews while the target, acceptance boundary and relevant inputs still apply. Reassess affected evidence after changes to code, normative Specs, executable Skills, dependencies, configuration, tools or environment, including excluded worktree inputs for a staged slice. A role change or delivery-scope confirmation alone invalidates nothing. Independent review may use implementer test evidence; required independent execution must run. Keep original evidence and verdicts with their owner, not a new ledger.

For required correction and re-review or an evidenced failure in delegated work, use [review convergence](references/coordination-review.md) for bounded passes, checks, fresh judgment and stops. Required failures remain incomplete.

Dependent writes require successful prerequisites; observe each required result rather than relying on a batch's final exit status. Recover tool failures within unchanged authority, inspecting uncertain effects before safe replay. Named checks and Commit's one-attempt rule remain binding.

## Coordinate only when needed and allowed

Work shape does not choose agent topology. An explicit worker request or binding worker requirement permits that bounded dispatch. Otherwise resolve workflow.delegation first: off by default; auto lets the user or main agent choose any number of workers, including none, within host limits.

Load [worker coordination](references/coordination.md) for actual dispatch, dependencies/shared-resource arbitration or required independent workers. Keep tightly coupled work local; never simulate missing worker identity or independence. Workers do not delegate further by default. Main retains integration and result acceptance; child passes do not establish integration coverage.

Answer status inquiries with current evidence and continuing intent, then proceed while authorized and unblocked. Use [interruption recovery](references/coordination-recovery.md) for pause, resume, environment or verification stops or unsettled effects and [focus continuation](references/focus-continuation.md) for a recovery snapshot or portable handoff. Revalidate authority, state and replay safety across sessions. Cancelling a wait does not stop workers or release resources.

## Maintain records and prepare delivery

For tracked work, apply the [current work record rules](references/work-model.md#current-work-records) during execution. Load them only when absent from context. Update affected Tasks/Verify directly when scope, contract, design and knowledge remain accurate; do not append attempts or postpone current-state corrections until archive. Use the same work model for Blockers syntax. Passing checks or recovery alone adds no whole-document rewrite. Focus supplies only missing recovery context, never acceptance or authority.

Ordinary completion and checkpoint commits leave Change open. Before a tracked commit, inspect actual remaining Tasks: incomplete work selects a checkpoint; all Tasks complete selects [delivery closeout](references/closeout.md), even with missing or failed verification. Reuse an explicit applicable checkpoint or closure choice without asking again. Also load closeout for established final delivery or an explicit close request. workflow.closeout is ask (default), auto or manual; no setting grants Git, push, publication, deployment, approval or human acceptance authority.

For necessary stable-knowledge updates, use [durable writeback](references/durable-review.md). Final delivery or closure also requires whole-Change convergence and consistency checks. Already-accurate records need no edit; readiness is not semantic acceptance.

Operate command-owned state through RSP commands. Persist only open and archived; derive readiness and routing. A complete Task list never closes work. Reopen is exceptional recovery requiring explicit authority: load [reopen recovery](references/reopen-recovery.md) only when actually needed.

Other conditional procedures:

- [Architecture knowledge](references/architecture.md) when coordinating work on modeled structure or responsibilities.
- [Setup and repair](references/setup-repair.md) before initialization, managed-asset inspection, upgrade or repair.
- [Groups and dependencies](references/groups-dependencies.md) for grouped work.
- [Context migration](references/context-migration.md) when a root/relevant legacy CONTEXT-MAP.md is found or migration requested; preserve context, discovery alone grants no migration.
- [Conflict handling](references/conflict-handling.md) for an intersecting Git operation.

## Return the result

Follow explicit response language, personal instructions, then conversation language. Existing artifacts retain their language; new artifacts follow explicit instruction, effective project settings, scoped instructions, then conversation language. Keep identifiers and machine values exact; load [language details](references/response-language.md) only for contested choices.

Report the outcome, decisive evidence, material limits and needed next action. Distinguish observed effects, checks, review and acceptance; unverified claims stay unverified. Missing Required evidence blocks only dependent completion. No mandatory phase receipts or repeated logs. Load [control outcome](references/control-outcome.md) only for a consumer needing its technical rendering. For unfinished work retain only the owner, authority, evidence, blocker and safe continuation needed by the next actor.
