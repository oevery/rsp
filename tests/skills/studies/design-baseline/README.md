# Separate the baseline from the Skill

Prepare three synthetic tasks in a fresh ignored directory:

```sh
mise exec -- python tests/skills/studies/design-baseline/prepare.py tests/skills/reports/design-baseline-inputs
mise exec -- uv run --frozen --project tests/skills python tests/code/tooling/evaluation_contract.py EvaluationContract.test_design_baseline_study_isolates_one_document
```

Use the [native procedure](../../README.md#select-and-run-tasks) only with
live authorization. Temporarily link each generated task into `tests/skills/tasks/`
under its own name, refusing collisions. Select `--task design-page-1 --task design-page-2 --task design-create --attempts 1 --agent codex`
in two separate jobs, `--no-skills` and `--skill skills/rsp-design`.
Remove only the links you created after snapshotting. Verify task locks,
workspace differences and fresh session identities before interpretation.

The [page request](page.md) and two conflicting desk examples are identical.
Only page 2 receives the [approved baseline](baseline.md). Neither example
alone implements the target: they disagree on frame and badge treatment.
The [relay probe](../design-relay/contracts.mjs) checks the same 96 states
against the target in every cell. Without the baseline the exact rule is
underdetermined. A mismatch measures information lost, not necessarily
poor judgment. Inspect the separate evidence criterion, actual assumptions,
unchanged files and shared behavior. Do not pool the cells into a win rate.

The [creation pair](create.md) uses the conservation lab materials without
either previous standard. Both writers have explicit permission to create
the lab baseline. No writer output enters the page comparison. One attempt
per cell is a diagnostic, not a reliability or cost estimate.
