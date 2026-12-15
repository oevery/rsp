# Audit design consistency

Inspect the requested product, states and platforms without correcting them.

## Follow observable differences

- **Theme reach:** vary theme, density or local overrides to expose consumers that bypass the active role. Equal defaults can hide a selection border using focus ink.
- **Meaning:** compare the same state across surfaces and different states within one surface. Check labels, non-color cues, state transitions and valid values mistaken for missing data.
- **Patterns:** compare variants, hierarchy, nesting, spacing and controls under equivalent inputs, platform and scale.
- **Knowledge:** could another surface follow one baseline? Look for implicit inheritance, duplicate owners, hidden business rules, unresolved references and missing runtime integration.

Search results are leads. Follow the active branch and overriding styles. A different value alone does not prove harm.

## Check claimed exceptions

Look for `@design-exception` and `@design-exception-file` in the affected code. Apply the [scope and reason rules](integration.md#design-exceptions), not a blanket suppression. Verify the actual target, stated need and design evidence. Inspect other aspects, siblings and states normally. An ambiguous target, empty reason, stale marker or unsupported claim warrants review; a bad comment alone does not prove a visual defect. An unmarked deviation may still be justified by authoritative evidence.

Separate confirmed drift, justified exceptions, unresolved decisions and unavailable evidence. Distinguish documentation gaps from runtime defects. Lead with reproducible states, source locations, expected and actual behavior, user impact and the smallest correction. Report a clean result when appropriate, not a score based on literal colors.
