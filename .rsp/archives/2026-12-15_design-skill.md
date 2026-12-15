---
kind: "feature"
---

# Change: design-skill

## Proposal

- Outcome: Ship `rsp-design` as an optional, self-contained interface design Skill. A product should be able to extract and audit a human-approved design baseline, then reuse it without automatic writeback or a page inventory.
- Scope: format provenance, design methods, package and adoption boundaries, and repeated live comparisons on synthetic tasks without private product identifiers or inputs. No new installer, required workflow step, consumer migration or publication.

## Spec

### ADDED
- Requirement: A product may use one scoped Google-format `DESIGN.md` and the standalone Skill without Core, an upstream checkout or a network connection. Distinguish design intent, behavior, references and runtime ownership.
- Requirement: Resolve needed file references relative to the original product document even during ordinary use, without eagerly loading sources or the full format guide.
- Requirement: Require explicit authority for creating, changing or retiring a design baseline independently of implementation. Treat local and file-level design exceptions as scoped evidence, never approval or a check suppression.
- Requirement: Distribution lists the optional package but manages only the seven defaults. Never remove a same-name project tree by guessing which generation it belongs to.

### Acceptance
#### Scenario: Project opts in independently
- GIVEN a project with no design package, a local copy or a historical `rsp-design`
- WHEN inspecting or reconciling the default environment
- THEN the optional package is neither required nor replaced; a differing copy is visible for manual resolution.

#### Scenario: Evolving a product
- GIVEN scoped design language, product behavior and existing theme consumers
- WHEN applying an ordinary page or auditing a legacy one
- THEN reuse semantic roles, report material drift and keep reference assets and page inventories out of the design contract.

## Design

- Keep routine reuse and baseline write protection in the entrypoint. Load distillation, integration, audit, migration and the [offline format reference](../../research/reports/2026-12-14T14-03-37Z.md#recommendation) only as needed.
- Explain confirmed exceptions next to the implementation or in the file header. Both forms identify an aspect and reason without extending the format or adding a registry.
- List the optional tree separately from the seven managed Skills. Preserve existing copies because the name alone cannot distinguish the former engineering Skill from the new one.

## Tasks

- [x] Register the Google format source and record its baseline and reuse boundary.
- [x] Implement standalone reuse, on-demand file references, baseline protection and scoped exception handling.
- [x] Separate optional ownership in inventory, updates and diagnostics; document adoption and migration in both languages.
- [x] Calibrate synthetic migration, browser and drift cases, including untrusted and obsolete exceptions, without private product inputs.
- [x] Compare extraction, write authority, cross-session transfer and multi-page evolution with and without the Skill; isolate baseline availability.

## Verify

### Required
- [x] Check package closure, security and packed resources for the revised Skill — static checks, offline packed install and 12 package tests passed.
- [x] Run build, typecheck and code tests including migration and default health — 142 tests passed.
- [x] Run repository lint — passed after a separate formatting-only fix to 26 existing TOML files.
- [x] Check offline native tasks, docs, project health and Change validity — 83 catalog tasks plus three study inputs, focused calibration, bilingual docs, doctor and check passed.
- [x] Calibrate reference solutions, regressions, protected inputs and the browser probe — Chrome accepted the reference and detected 62 violations in the original CSS.

### Optional
- [x] Compare `--no-skills` with only `rsp-design` — [initial cases](../../research/reports/2026-12-14T15-07-31Z.md), [controlled repeat and Chrome checks](../../research/reports/2026-12-14T15-55-06Z.md).
- [x] Verify independent sessions, handoffs and unseen-page behavior — [eight relay chains](../../research/reports/2026-12-15T00-33-07Z.md).
- [x] Test [extraction, audit and write authority](../../research/reports/2026-12-15T01-21-15Z.md) and [document availability and first-time creation](../../research/reports/2026-12-15T01-40-34Z.md).
- [ ] Obtain native semantic verdicts for the CSS case with the corrected verifier under separate live authorization.

### Conclusions
- Earlier candidates exposed migration ambiguity and an unrequested baseline rewrite without Skills. These comparisons are not acceptance of the final candidate.
- Four CSS trials remain unscored after a missing HTML converter blocked the judge. Offline replay with corrected text input and browser checks do not replace semantic verdicts.
- In the final comparison, both readers with a baseline matched 96/96 states, both without it 48/96. No Skill body load was observed for the Skill arm without a baseline. One attempt per condition does not establish a Skill effect, reliability or visual preference.

## Blockers

None
