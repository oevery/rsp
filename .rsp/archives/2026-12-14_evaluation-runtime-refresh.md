---
kind: "ops"
summary: "Refresh Node and Python dependencies and adopt native Harbor Codex execution while preserving routed models and executor usage evidence."
---

# Change: evaluation-runtime-refresh

## Proposal
Refresh the locked Node and Python dependencies used by the package and the
evaluation image. Retire workarounds superseded by Harbor without changing
product Skills, executor or judge models, reasoning effort or historical results.
No paid evaluation, release or deployment is included.

## Spec
### MODIFIED
- Requirement: [Distribution](../specs/distribution.md) identifies the locked
  evaluation dependencies in `tests/skills/pyproject.toml`. This refresh uses
  Harbor 0.28.0 and harbor-rewardkit 0.2.4 with Codex 0.177.4 in the image
  and default job. Preserve routed model identity, execution evidence,
  grading and replay boundaries.

### Acceptance
#### Scenario: Run against a refreshed image
- GIVEN the frozen dependency graphs and matching packaged CLI
- WHEN preparing a native job and evaluating offline controls
- THEN the configured model identifier remains intact, the verifier receives
  the intended artifacts and offline controls do not claim semantic acceptance.

## Design
Keep Node 22 types and Python 3.13. TypeScript 6 satisfies the Vitest ESLint
plugin without a pin. Panda CSS no longer needs a PostCSS override; VitePress
still requests Vite 5, so retain its scoped Vite 6 override.

Harbor owns model-name preservation, Codex home, parent/child trajectory
conversion and metric aggregation. RSP uploads the selected catalog and
restricts mixed logs to the recorded executor tree. Exclude inherited child
history and withhold aggregate usage when session totals are incomplete.
When native metrics omit recorded usage, retain the complete session counts
without reporting partial cost or inventing trajectory steps.
Preserve per-session evidence and interpret historical reports without rewriting them.

## Tasks
- [x] Refresh the Node package and evaluation dependency graphs.
- [x] Align the job, adapter, image and tests with native execution.
- [x] Reconcile the distribution contract, viewer notices and maintainer instructions.

## Verify
### Required
- [x] Frozen Node and Python installs, Python dependency consistency and npm audit review.
- [x] Build, lint, typecheck and code tests.
- [x] Viewer, bundled notices, installed package and documentation checks.
- [x] Offline task schemas, evaluation contracts, native judge controls and historical usage comparisons.
- [x] Image build, native Codex container check and offline oracle/nop controls for `doc-export` and `implement-checkout`.

### Conclusions
- The remaining low KaTeX advisory affects the ESLint Markdown dependency, not the viewer.
- VitePress's DocSearch dependency still declares React peers below 19.
- The local model catalog lacks the unchanged default executor entry.
- Offline controls do not verify live executor or judge behavior.

## Blockers
None
