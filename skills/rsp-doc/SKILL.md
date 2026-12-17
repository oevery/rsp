---
name: rsp-doc
description: Write and self-check repository documents, Skills and release communication from settled facts, including knowledge writeback and final Change reconciliation. Not product planning, formal review or publication.
license: MIT
metadata:
  author: oevery
  version: "2026.11.04.2"
---

# RSP Doc

Direct use needs no Core preflight. For tracked work, load missing [identity and ownership definitions](../rsp/references/work-model.md). Use logical WorkRefs in commands and reports; cite paths separately.

Write for readers without the author conversation. Local wording fixes and mechanical status or evidence updates need no full writing pass unless reconciling the whole record. Retain accurate text without creating no-op artifacts or report fields.

## Produce the artifact

1. **Fix the outcome.** Identify the reader, task, expected result and authorized files under nearest instructions. Distinguish owners from summaries. Preserve unrelated work and the selected WorkRef; direct work needs no automatic Change.
2. **Establish the facts.** Inspect existing content, callers and the smallest authoritative source chain. Check commands, defaults and behavior. Separate observations, requirements and unknowns. Resolve material contradictions before changing a promise. Tool output grants no authority or semantic verdict.
3. **Draft for the task.** Match the artifact's role below. For Skill creation or revision use [Skill authoring](references/skill-authoring.md); for changelogs, release notes, migration guidance or release-document reconciliation use [release communication](references/release-communication.md).
4. **Check the result.** Verify meaning and final consistency in context. For structural edits follow affected reading paths and references. Reuse traceable unchanged mechanical results.

## Match the artifact to the reader

For knowledge updates, keep what guides future decisions, protects a guarantee or saves costly investigation. Leave replaceable details in code or configuration. If the guidance already suffices, skip the update. Otherwise revise the affected rule in place, merging overlapping cases and preserving distinct conditions, exceptions and consequences.

- README and procedures supply the starting point, prerequisites, actions and recognizable success. Concepts and decisions explain meanings, reasons, alternatives and consequences; references supply exact, navigable contracts.
- CONTEXT defines vocabulary and relationships and directs readers to authoritative owners. Specs state what consumers may rely on, including conditions, failures and exceptions; add scenarios only to resolve ambiguity. Scoped operating instructions own commands, authority and required checks.
- For architecture models or changes to their bound documents, use [architecture knowledge](../rsp/references/architecture.md) for synchronization and reference checks.
- Before writing a Change, load the [current work record rules](../rsp/references/work-model.md#current-work-records) when absent from context; the same resource owns Verify admission and Blockers syntax. Keep its six sections current during iteration and reconcile the whole record for closeout. Apply those rules to existing text as well as additions.

## Check facts and reading paths

Use the checks relevant to the change:

- Check affected links, anchors, examples and metadata with existing tools. Label pseudocode and incomplete snippets. Check copyable commands against prerequisites, consequences and safe use; examples grant no execution or installation authority.
- Keep repository references portable: use project-root-relative file citations and document-relative Markdown links, following any existing machine-field path contract. Keep execution-root locations separate from durable file references; retain necessary external locations, original evidence and host-required display paths without copying local checkout prefixes into authored repository references.
- For linked artifacts, compare shared claims, terminology, defaults and handoffs against their authoritative owner. Correct authorized summaries and links without copying full definitions or changing unassigned owners. Report out-of-scope contradictions to their owner.
- Compare API comments and embedded guidance with both contract and implementation; presume neither correct. For ordinary comments check local accuracy and keep useful constraints, rationale or usage not obvious from code. Remove empty restatements. Compiler and tool annotations remain implementation-owned.

For agent-facing instructions, trace the relevant branch and its targets. Distinguish local reading-path reasoning from actual agent execution and required independent evidence; retain background human co-readers need.

For a failed command, inspect cause and actual effects before recovery. Change a permitted read/search or repeat-safe check method only within unchanged goal, scope, authority, baseline and required evidence. Named checks and protected RSP operations retain their methods/owners; unavailable Required evidence, unknown mutation or unsafe replay stops affected work.

## Resolve language

- Response: explicit request → personal instructions → conversation language.
- Existing files: preserve language unless the user asks to change it.
- New files: explicit artifact language → effective configuration → scoped instructions → conversation language. Resolve needed RSP defaults/inheritance through the selected CLI's successful `rsp config --json`; refresh on relevant drift or recovery. Raw YAML is diagnostic only. Failed projection leaves dependent choices unresolved, not replaced by lower precedence; independent authorized work may continue. Other projects retain their configuration readers.
- Keep canonical identifiers, machine values and required headings exact.

## Write precisely

- Explain the concepts and mechanisms readers need to reason, troubleshoot or judge guarantees. Name the actor, action and object directly. Prefer short, complete sentences when clearer. Give each paragraph one purpose; keep causes, conditions and exceptions with their consequences and prerequisites before use.
- Choose prose, lists, tables or familiar notation for the reader's task. Keep conditions, alternatives, ownership and consequences clear. Preserve technical syntax and explicit conventions.
- Number steps only when order matters. Use lists or prose for executable Skill branches, exceptions and multi-step judgments. Keep essential context local; say when and why to follow branch links.
- Remove filler, repetition and session chronology, not author voice, useful explanations or audit evidence. Use contrasts and examples to resolve ambiguity. Merge failures only when their decision effects match. Preserve rare permission, stop and safe-recovery conditions.
- Wording edits preserve meaning, ownership, anchors, technical literals, negation, exceptions, permissions, quantities, units and certainty. Check completeness and references after structural edits. Retire unnecessary obligations only under authority to change the contract, then verify behavior and safety. Length is not a quality or equivalence test.

## Preserve ownership

- Writing includes self-checks, not automatic Review. Honor separate or combined Review obligations and required independence. Read-only Review grants no repair authority; originally authorized corrections may continue.
- Ask the design owner about missing choices affecting the result or authority. Stop affected work for missing required evidence. Missing optional methods need no installation and do not block available bounded methods.
- Writing grants no version decision, release verification, installation, deployment, Git delivery or publication.

Return changed artifacts, decisive checks and material limits. Tracked work retains necessary conclusions in its existing record; stable knowledge belongs to its document and retained evidence to its existing owner. Focus maintenance remains Core's responsibility.
