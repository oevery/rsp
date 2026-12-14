# Complex shaping

Read for authorized planning with multiple material decisions or independently acceptable outcomes with dependencies/integration. This method does not select agent topology.

Keep cohesive corrections within the authorized Change. Changes to behavior, acceptance, interfaces, scope, mutation authority or external action need an owner decision, not a configuration setting.

## Close material decisions

Order unresolved decisions by implementation impact. Apply Shape's clarification rules, write authorized answers into their owning sections and reapply the Shape Ready gate. Keep unsettled decisions in `Blockers`.

Use an installed interview or grilling capability only when the work boundary is known, the remaining choice is high-risk, and the user selects deeper exploration. Consume its settled decisions afterward; it owns no RSP state.

## Choose a complex owner

Apply the [ordinary owner boundary](planning.md#choose-and-name-the-owner). Shared files, modules, deadlines or checks alone do not establish cohesion. Keep independently implementable, focusable, verifiable, reviewable, archivable and reversible outcomes separate. Group them only for dependencies or shared integration.

Within a Group, keep each outcome as a direct child Change even when the children share a broad integration, release, or acceptance gate. The Brief owns that aggregate gate plus the shared goal, constraints, slices, completion, and durable outcomes. Child Changes own their outcome, implementation tasks, focused verification, lifecycle, and exact `requires` edges. Group completion gates closing the Brief; it does not prevent a child from archiving unless that child declares the dependency.

Use an Overall Delivery Change when independently closable semantic owners converge on terminal versioning, packaging, migration, authorization, or publication. It remains an ordinary six-section Change:

- Proposal, Spec, and Design name the terminal outcome, upstream owners, aggregate completion contract, and static ownership map;
- Tasks and Verify contain only terminal delivery operations;
- references point to upstream outcomes without copying their tasks, checks, progress, or live status;
- exact prerequisites remain ordinary Change `Blockers`.

A permission needed only for a later external task belongs in that task and its constraints. Promote it to an active `Blocker` only when it prevents the next executable work; do not block versioning, packaging, or other authorized preparation prematurely.

Do not add a nested Group, delivery-map file, phase entity, or persisted wave plan. If one existing Change or Group already owns the complete outcome, return that owner unchanged.

## Completion criterion

Finish complex shaping when the smallest sufficient owner is selected, every direct slice or upstream owner has one clear boundary, dependencies live only in child or terminal Change `Blockers`, no live state is duplicated, and every executable Change passes the ordinary Shape Ready gate.
