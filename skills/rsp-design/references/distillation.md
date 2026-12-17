# Distill a product's design language

Identify who uses the product, for what task and under which viewing conditions. Choose one scope per independently evolving language. For a new baseline prefer the product root beside its `AGENTS.md` when present. This is a project convention, not Google syntax.

Compare surfaces serving different tasks. What makes them recognizable as the same product? Which differences help users scan, read or act? For example, a queue and its detail view may share a distinctive status cue but use different spacing to support comparison versus reading. Keep inferred reasons separate from confirmed intent.

## Resolve competing evidence

Compare a recurring pattern with a counterexample across states, surfaces and modes. An approved correction can outweigh a gallery of older screens. Separate signed decisions from prototypes, retired code and [local exceptions](integration.md#design-exceptions). A mockup cannot approve a feature.

Trace live imports, tokens, component defaults and overrides. For rendered evidence note the viewport, scale, state and theme. Screenshots suggest proportions, not precise dimensions, font identity or hidden behavior. Identify missing evidence and distinguish observations from proposals.

## Keep only transferable decisions

- Describe what to recognize first, how spacing groups content, which conditions select variants and which cues must coexist. Name conditions, not pages: a constrained picker can be compact while its detail pane stays regular.
- Map meaning before values. A calendar's identity and a confirmed appointment may share green without sharing a role. State who supplies defaults, which overrides win and what stays fixed across themes.
- Preserve approved measurements and exceptions. For example, if a single line of validation feedback must leave controls in place, record that constraint. Leave the validator, component wiring and incidental geometry in code.
- Revise the applicable rule in place. Link to the product spec for domain rules when needed. Keep page history, verification records and unconfirmed choices out of the baseline.

Test the result on an unfamiliar surface. Could a reader choose the right hierarchy and states without copying a screen? Identify partial coverage. Return unresolved choices and implementation gaps separately; do not promote frequent overrides into rules.

Keep only durable source IDs, restrictions and state locators needed for future decisions. Use ordinary Markdown links for external material and [file references](design-md.md#file-references) for eligible local sources. Keep large collections outside the daily reading path; do not create an index by default.
