# rsp

<!-- rsp:begin -->
## RSP Entry

RSP tracks current work, stable specs, and archives under `.rsp/`.

Use supplied or confirmed paths; discover only missing paths or applicable ancestor instructions, without overlapping whole-tree scans:
1. Nearest `AGENTS.md` for project or module instructions.
2. Root `CONTEXT.md` if present, then the relevant nearest `CONTEXT.md` for domain language, relationships, and navigation. If a legacy `CONTEXT-MAP.md` remains, retain its relevant context and use Core's context-migration branch; discovery alone does not authorize migration.
3. Establish the request's scope, authority and existing owner. A clear bounded request selecting one capability with sufficient owner facts loads that project Skill directly from `.agents/skills/`, without a Core or Focus preflight. For tracked work read the selected Change; for grouped work read its sibling Group Brief first. Read only relevant Specs and Decision Records under the configured authoritative path.
4. Load `rsp` at `.agents/skills/rsp/SKILL.md` for unresolved routing or ownership, actual cross-capability coordination, or lifecycle operations. Read `.rsp/focus.d/` only when needed to resolve or recover the owner; marker paths are open-work candidates and optional bounded Markdown is recovery guidance, not authority. An explicit WorkRef or the user's mentioned Change selects first; otherwise use current status and dependency evidence.

Direct capability invocation does not make tracked work untracked. Preserve existing Changes, required tracking prerequisites, Group dependencies, independent review and permission boundaries; missing prerequisites stop dependent work. Skills are the only workflow: hosts may discover them or read them directly, but a missing or unusable required Skill stops dependent work and must be reported as an incomplete installation. Do not use retired Rules or install implicitly.
Do not treat `.rsp/specs/` or `.rsp/changes/` as replacements for nearest `AGENTS.md` or `CONTEXT.md`.

This RSP development checkout explicitly selects source mode through `.rsp/source`. Build the current source with `mise exec -- pnpm run build`, then use `mise exec -- node dist/cli.mjs <command>` from this checkout for every CLI operation. Skill examples use `rsp` as shorthand for this local invocation. Do not substitute a registry package, global CLI or another checkout, even when its version matches. Package version metadata is not source identity; retain the commit, uncommitted diff and build inputs for candidate evidence. Authorized `update` reconciles this checkout's managed environment from its local source and keeps source mode; it does not select a published version.
<!-- rsp:end -->

## Project Development

- `mise.toml` declares the maintainer Node, pnpm, Python and uv version ranges. Run repository tools through `mise exec --`; uv uses the mise Python without downloading a second interpreter. Dependency versions remain in pnpm-lock.yaml and tests/skills/uv.lock. The evaluation image builder resolves installed runtime versions through mise; Docker/Compose are host prerequisites.
- Bundled assets in the repository root are the authored package sources.
- This maintainer checkout uses `mise exec -- node dist/cli.mjs <command>` after building the source candidate. Do not replace it with the registry package merely because its version string matches; source behavior may be unreleased. Rules are retired; edit authored Skills, not discovery projections.
- Required implementation coverage uses `mise exec -- pnpm run build`, `mise exec -- pnpm run lint`, and `mise exec -- pnpm run test`. Reuse traceable passing results while their relevant inputs and tested boundary remain unchanged; run only missing or invalidated coverage. For document/Skill-only changes, use affected package, resource, document and offline case checks rather than repeat unaffected code checks. Explicit execution or independent-acceptance requirements still apply.
- Keep observable CLI, packaging and maintenance-tool regression tests under `tests/code/`; evaluate Skill behavior with native Harbor tasks/jobs and harbor-rewardkit pinned in `tests/skills/pyproject.toml`. Install the locked environment with `uv sync --project tests/skills --frozen`; run offline native task schema checks with `uv run --project tests/skills python tests/skills/evaluate.py check`. Package release aggregates local checks and only this offline Skill check; never start paid model calls automatically. Native `jobs/default.yaml` owns agent skills and job settings; follow `tests/skills/README.md` for separately authorized execution, calibration, resume and regrade. Keep private run evidence under ignored `tests/skills/reports/` and selected research conclusions in time-named Markdown under `research/reports/`. Never reinterpret historical verdicts as current acceptance.
- Keep tests focused on observable behavior and public command output rather than duplicated generated content or Skill prose fragments.

## Project Skill Dogfooding

- Use the repository-discovered `rsp`, `rsp-shape`, `rsp-implement`, `rsp-doc`, `rsp-verify`, `rsp-review`, and `rsp-commit` Skills for matching work in this checkout. Shape owns bounded read-only design; Implement owns diagnosis, justified test-first work, and authorized fixed-finding corrections. Review owns explicitly bounded report-only structural discovery through its conditional method. Core selects conditional coordination only for a real obligation, not ordinary single-owner continuity. This self-host uses workflow.delegation: off and workflow.closeout: ask. Explicitly required independent review remains a separate obligation. Ordinary completion and checkpoint commits keep work open; tracked commits with completed Tasks select the Skill's closeout decision even with verification gaps. Archive still requires authority and fresh gates. Configuration grants no product, Git, remote, publication, approval or human-acceptance authority.
- These entries are live projections of the authored package sources under `skills/`; edit the authored source, not `.agents/skills/`.
- Default `rsp-doc` owns repository-document, Skill and release writing through conditional artifact methods. `rsp-review` remains read-only, including release-document checks; both apply the writing-quality contract with standalone guidance.
- Maintainer `author-rsp-skills` adds local Change, provenance and evaluation requirements to Doc's Skill method; these requirements do not apply to ordinary project Skills.
- Treat host metadata limits as hard constraints, but do not use Skill body or reference word-count ceilings as correctness gates. Review concision semantically: remove duplication and unnecessary prose without losing trigger, authority, action, stop, return, or conditional-loading behavior.
- Keep overlapping global engineering workflow Skills disabled in the maintainer environment while dogfooding so RSP capability gaps remain visible. Codex currently supports Skill disablement in user config, not project `.codex/config.toml`; do not add a misleading project-local disable list.

## Maintainer Research

For upstream preparation, source distillation, or cross-source model synthesis, load the repo-local `distill-upstream` skill. Keep research under `research/`; promote selected recommendations through a normal RSP change.
