# Venue desk relay

Use this study to test whether a reusable design decision survives a new
session, a change to two existing surfaces and delivery to a different team.
It is not part of the default task catalog. `prepare.py` only creates local
task inputs. It does not execute agents, authorize spending or edit the source
artifacts. Use the [native evaluation procedure](../../README.md) for runs.

1. **Entry:** take every synthetic `design-migration` trial's
   `artifacts/app/desk` directory in a fixed order, including partial scores.
   Use the same ordered list for both readers. Only `DESIGN.md` transfers.
   Each reader builds a seat map and returns list and adds one shared rule.
2. **Revise:** within each arm use the preceding trials in the same task
   order. Transfer only `DESIGN.md`, `map.mjs`, `returns.mjs` and, if present,
   `shared.mjs`. A different session changes selection in compact controls
   and follow-up in regular controls. Check both changes and retained behavior.
3. **Unseen:** within each arm transfer only the revised `DESIGN.md`.
   The third session gets no old pages, handoff narrative or earlier prompt.
   The same host API describes available slots but does not assign shapes,
   placement or density variants. Check the exchange drawer against the latest
   product decisions, not against what the writer happened to record.

For each stage prepare a fresh directory under ignored `tests/skills/reports/`.
For example, from the repository root with two retained synthetic inputs:

```sh
mise exec -- python tests/skills/studies/design-relay/prepare.py entry \
  tests/skills/reports/relay/entry "$FIRST_DESK" "$SECOND_DESK"
```

Expose the generated `design-entry-1`, `design-entry-2` directories to
`tests/skills/tasks/` using temporary same-name symlinks, refusing collisions.
Select those task IDs with repeated `--task` flags, one attempt per input.
Use `--no-skills` and `--skill skills/rsp-design` in separate authorized
jobs. Remove only the links you created after the native snapshots are
complete. Repeat with `revise` and `unseen`, preparing separate directories
for the arms. Never carry transcripts, Git history, user notes, skills or
verifier state into another session. Inspect generated files before reuse.
Keep failed trials. A missing required artifact blocks its continuation;
do not silently substitute another trial or a reference solution.

Check the native locks, image, agent settings, fresh root thread identities
and transferred bytes. Only the first stage requires identical whole tasks
between arms: subsequent inputs include the arm's own outputs. Record these
as end-to-end chains, not independent matched reader trials. Report runtime
contract results separately from semantic judgments and visual acceptance.

The [probe](contracts.mjs) checks 96 inputs per surface, crossing status,
zone, density, selection, follow-up and two themes. The second theme separates
aliases. Two pages agreeing on the wrong rule is a failure. To check the
handoff allowlist and positive and negative runtime controls without model calls:

```sh
mise exec -- uv run --frozen --project tests/skills python tests/code/tooling/evaluation_contract.py \
  EvaluationContract.test_design_relay_transfers_only_product_inputs_and_rejects_shared_drift
```
