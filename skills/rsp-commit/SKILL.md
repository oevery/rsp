---
name: rsp-commit
description: Answer commit-readiness questions read-only, or make one exact local commit with separate authorization. Preserve unrelated work. No implied lifecycle, remote delivery or history-rewrite authority.
license: MIT
metadata:
  author: oevery
  version: "2026.11.06.1"
---

# RSP Commit

Direct use needs no Core preflight. For tracked work, load missing [identity and ownership definitions](../rsp/references/work-model.md). Use logical WorkRefs in commands and reports; cite paths separately.

Readiness questions authorize inspection and applicable checks only. Stage and commit only with current local authority, one exact owned boundary and applicable passing verification. Neither availability nor a Core handoff grants Git authority.

Responses follow explicit instruction, personal instructions, then conversation language; existing artifacts retain theirs. Commit prose follows explicit commit-language instruction, effective configuration, nearest repository authority, then clear recent non-merge style. Response language does not select it. Preserve commands, identifiers, Conventional types/scopes and trailers.

Resolve needed RSP defaults/inheritance through the selected CLI's successful `rsp config --json`, refreshing on drift or recovery. Raw YAML is diagnostic only. Projection failure leaves dependent language unresolved before staging; history cannot replace it, while independent authorized inspection may continue. Resolve material conflicts with the owner.

## Establish the delivery boundary

Resolve the smallest request: kind, purpose, owner or summary, real included WorkRefs when relevant, exact paths, current local authority, applicable verification pointers and lifecycle evidence only when applicable. Derive these facts from direct user intent or Core's bounded handoff; do not require a transport schema or create a second source of truth.

| Kind | Identity and applicable evidence | RSP trailers |
| --- | --- | --- |
| direct | One confirmed direct outcome permitted by project tracking rules | none |
| change | One real WorkRef | RSP-WorkRef |
| integration | At least two real WorkRefs and one evidenced shared delivery boundary | included RSP-WorkRef values |
| group | Group reference, included WorkRefs and one wave or closeout boundary | RSP-Group and included RSP-WorkRef values |
| release | Confirmed release identity and release-boundary evidence | only real included WorkRefs |

A durable owner is a Change WorkRef or Group reference; included children never replace it. Direct, integration and release may have no durable WorkOwner. Integration creates no Group, direct creates no Change, and commit count is independent from Change count.

Purpose is separate from kind:

- A checkpoint keeps the Change open and delivers a verified current slice without claiming completed acceptance, closing an issue or requiring archive.
- A terminal delivery claims completion only for its selected boundary. Tracked terminal inputs require complete Tasks, decisive Required Verify and no active blocker; legacy unclassified Verify is Required. Optional omissions remain explicit but do not block. Direct work uses its own acceptance, not an invented lifecycle gate.

Before staging tracked work, inspect Tasks and actual remaining scope for each included WorkRef. Incomplete work selects a verified checkpoint. Completed Tasks trigger [Core closeout](../rsp/references/closeout.md) even for generic commit requests or incomplete or failed Required checks or review. Reuse an applicable explicit checkpoint or closure choice. Never infer Group completion from children.

Pause for the owning capability to correct stale records, write knowledge or perform authorized lifecycle work. Require any selected archive or Group closeout and its inspected diff before staging. Commit never performs that work. Lack of lifecycle authority alone does not bar an otherwise authorized checkpoint.

## Audit before staging

Read nearest authority and the selected current owner, plus the relevant Brief/children or archive when needed. Inspect status and the cached diff. Account for all staged, unstaged and untracked changes. Reread decisive verification and applicable lifecycle facts; copied handoff prose is insufficient.

Consult recent non-merge messages when a needed convention remains unresolved under the precedence above or the task requires historical comparison. Readiness alone needs no message history. Git state and ancestry checks still apply.

Reuse traceable passing results while relevant content, dependencies, configuration, tools, inputs and environment still apply. Run only authorized missing or invalidated checks with settled scope and method, or explicitly required executions; entering Commit alone requires no rerun. Failed or unavailable required evidence stops delivery.

Resolve MERGE_HEAD, CHERRY_PICK_HEAD, REVERT_HEAD, rebase-merge, rebase-apply and sequencer through `git rev-parse --git-path`, not a presumed `.git` directory. Any active operation or incomplete inspection stops ordinary delivery before staging.

Leave the index unchanged on missing or ambiguous authority, stale evidence, invalid kind or purpose, unrelated staging or inseparable mixed ownership. Preserve owned partial staging unless the exact additional content is authorized. Never broaden paths, unstage unrelated work or reset the index to make a boundary fit.

Before reporting eligibility, confirm verification covers the exact proposed content. Matching filenames or a working-tree pass containing excluded changes is insufficient. For a staged slice, compare evidence with the current index. Check excluded code, configuration, fixtures and generated inputs for invalidation. Obtain missing evidence within authority or report the gap; preserve unrelated work.

**Readiness only:** report eligibility, gaps and the next owner here. Do not stage, prepare files or commit.

## Review the final index and message

Only for authorized delivery after the audit passes, load [exact delivery](references/delivery.md) **before staging or preparing files**. Gate each write on its own prerequisites. Bind the message and verification to the reviewed index and HEAD, not a worktree approximation.

## Execute once and observe

Use the same delivery method through post-commit inspection. Preserve hooks and signing; stop on drift, incompatible requirements, mismatch or incomplete evidence. One native Git attempt only. After an attempt or uncertain effects, inspect and preserve actual state without retry, amend, reset, rollback or repair commit. Core cannot substitute for Commit.

## Return the result

Concisely report kind and purpose, owner or refs when relevant, commit SHA when observed, delivered paths and message subject; include remaining work and material omissions when present. Retain the complete message and content/history observations as evidence; expand them when requested or needed to explain a mismatch, not as routine output. For a stop, name the missing condition, observed Git effects and safe next action. No stage grants push, tag, publication, deployment, approval, cross-branch integration or history rewrite.
