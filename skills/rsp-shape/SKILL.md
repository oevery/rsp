---
name: rsp-shape
description: Answer bounded design questions read-only, resolve material choices with their owner, or plan authorized Changes and Groups. Not approval, implementation or final-record cleanup.
license: MIT
metadata:
  author: oevery
  version: "2026.11.04.1"
---

# RSP Shape

Direct use needs no Core preflight. For tracked work, load missing [identity and ownership definitions](../rsp/references/work-model.md). Use logical WorkRefs in commands and reports; cite paths separately.

Shape advises or writes authorized plans, never implements. The DecisionOwner approves material choices. Doc may word settled decisions and reconcile final records, not decide unresolved questions.

Responses follow explicit instruction, personal instructions, then conversation language. Preserve existing artifact language and canonical identifiers, commands and values. New artifacts follow explicit instruction, effective configuration, scoped instructions, then conversation language.

For needed RSP settings, including defaults and inheritance, use the selected CLI's successful `rsp config --json` summary, not raw YAML. Refresh on relevant drift or recovery. Projection failure blocks only dependent choices; return material conflicts to the owner.

## Establish the boundary

Read the request, authority, nearest project context and decisive evidence. For tracked work read the Brief when grouped, then the selected Change. Advice stays read-only with or without a WorkRef; updating Design requires explicit artifact authority.

For structural or responsibility decisions, use [architecture knowledge](../rsp/references/architecture.md) to inspect any existing model and distinguish current facts from proposed design.

A request to shape, create or refine a Change grants only that artifact authority unless edits are prohibited. Preserve unrelated work.

Route concrete or ready work to implementation only when authorized and no design/planning question remains. An explicit read-only design request still ends with its report. Do not rewrite settled work for style or completeness.

## Resolve material ambiguity

Inspect the repository before asking. Ask for unresolved owner decisions affecting behavior, data, interfaces, compatibility, safety, ownership, migration or acceptance. Reuse settled answers until evidence invalidates them. Ordinary implementation choices within that contract need no new decision or planning pass. Write only authorized answers.

Derive requirements and acceptance checks from settled authority. Do not make a preferred implementation or unsettled public behavior, failure contract, default or compatibility choice mandatory. Keep replaceable internal choices in Design, label material alternatives as proposals and put readiness-blocking decisions in Blockers.

Choose permitted methods within the branch. Recover a diagnosed read/search fault against unchanged goal, scope, authority, baseline and evidence. Inspect artifact/focus effects before replaying planning mutations; unknown effects or unsafe replay stop that action. Required RSP commands/checks cannot be replaced by prose or tool status.

Group independent questions when useful. Resolve a prerequisite before asking questions that depend on its answer. For deep clarification, ask one DecisionOwner question per turn. Resume from fresh facts without restarting the workflow for a method change.

For a bounded design question, load only the relevant [domain modeling](references/domain-modeling.md), [module and seam design](references/module-seams.md), or [reversible exploration](references/reversible-exploration.md) method. Read [deep clarification](references/deep-clarification.md) only for explicit rigorous challenge or dependent high-risk decisions. Advice does not create or modify an artifact, authorize a disposable code probe, or turn a recommendation into product authority.

Read [external issue input](references/external-issue-input.md) only when a Change declares an issue relationship or the request asks to shape from an issue URL.

## Choose the owner

Only for authorized planning, load [planning and readiness](references/planning.md) before choosing or naming an owner, writing a Change or Group, or updating Design. It covers Focus protection and the Shape Ready gate.

Read [complex shaping](references/complex-shaping.md) when authorized planning involves multiple material decisions or independently acceptable outcomes with dependencies/integration. Work shape does not enable agent delegation.

## Apply the Shape Ready gate

For planning, return the ready Change WorkRef or Group reference, artifacts and decisive evidence only after the [Shape Ready gate](references/planning.md#apply-the-shape-ready-gate) and any required focused check pass. Core can continue the authorized objective without another user request.

For read-only design, lead with the recommendation and decisive evidence. Include credible tradeoffs, owner decisions and a next action only when relevant to the current question; do not restate settled context or force a planning report. Create or mutate no plan automatically.

Unresolved material choices or mutation authority keep work open. Return the highest-impact blocker with evidence, DecisionOwner and required answer. For other blockers name the missing input, next owner and safe resume condition. Use machine fields such as `StopDisposition` only for actual consumers.
