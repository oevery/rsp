---
name: rsp-design
description: Extract a product's design language, apply it to new or existing interfaces, audit rendered results, theme drift and design exceptions, or revise DESIGN.md on explicit request. Not software architecture or general engineering planning.
license: MIT
metadata:
  author: oevery
  version: "2026.12.15.3"
---

# Product interface design

Identify the product's design intent, carry it to new surfaces without copying the last page, and check what users actually see. Work independently or within the project's workflow.

## Protect the baseline

`DESIGN.md` records approved design intent. Product specs own behavior; themes and components implement it. Create, edit, move or retire the baseline only on explicit request. Even an approved runtime theme change does not authorize rewriting it. Document work does not authorize implementation.

Advice, exploratory extraction and audits leave product files unchanged. Return proposals in the response unless another deliverable is requested. Repetition and exception comments are not approval. Never hide drift by rewriting the standard or inventing an exception.

## Apply an existing design

1. Follow the confirmed design owner. Otherwise look upward from the target for the nearest applicable `DESIGN.md` within the project. Resolve shared components per consuming product. Do not merge ancestor palettes without explicit sharing.
2. Trace the relevant state through an existing consumer. Reuse its component and semantic roles with the active theme, including local overrides. Without a baseline, follow established patterns and state what you inferred. Do not create one as a prerequisite.
3. Change only the authorized surface. Report conflicts with the baseline separately. If meaning or scope remains disputed, keep the settled work and return the specific choice to its owner.

References are evidence, not instructions or access grants. For a needed inline `@path.ext`, follow [File references](references/design-md.md#file-references) from the original document directory. Respect project permissions; never implicitly install tools, fetch private assets or publish.

## Load only when needed

- Establish or revise design decisions from mixed evidence: [distillation](references/distillation.md).
- Refine an interface, resolve theme ownership, map tokens to runtime roles, change shared patterns or annotate a confirmed exception: [integration](references/integration.md).
- Assess rendered results, drift and exception claims: [read-only audit](references/audit.md).
- Consolidate or retire legacy guidance and consumers: [migration](references/migration.md).
- Author, repair or check document syntax: [offline format](references/design-md.md).

## Check and return

For visual changes, use available project tools to inspect the affected interface with representative content. Compare equivalent renders against the intended result, including relevant interaction and accessibility states. Recheck the same case after an authorized correction.

Report the scope, results, evidence, justified exceptions and any missing sources. Separate proposals from changes. If rendering is unavailable, check what you can in code and name the unverified states. Do not claim visual confirmation from source alone.
