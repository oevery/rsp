# Apply the design in the running product

For a local refinement, preserve the product's recognizable cues and change only what helps the task. A new visual direction needs redesign scope; it does not by itself change the approved baseline.

## Choose controls and layout

- Choose controls by behavior. Check existing components and variants against the intended interaction, states and visual hierarchy. Customize only for a concrete gap.
- Group content by what users need to read or compare. For hard-to-scan rows, try aligning values before replacing the list with cards. Keep primary actions reachable as content grows.

## Match a reference

Before choosing components, inspect the reference layout and trace what opens, what users can select and what survives cancellation or return. Preserve grouping, reading order, action placement and status hierarchy. Check replacements in context before claiming equivalence.

Compare fields and actions in each key state before and after the change. Confirmed product decisions take precedence. A mockup alone authorizes no feature. Omit sample data or suggestions without a product source and report missing capabilities or unavailable states.

## Resolve values at the consumer

- Code-first: keep values in the runtime theme. Trace library defaults, variants and nested overrides. Do not read a default palette in place of the active role. Check any published tokens against their owner.
- Design-first: follow the project's token conversion or synchronization path. If none exists, map roles directly in the existing theme and components. Verify the result in a component; editing Markdown alone does not update the runtime.

## Map design tokens to the runtime theme

Exact values in `DESIGN.md` specify the result, not literals to copy into each consumer.

1. Reuse a semantic token, component variant or theme scale when it matches both the role and the resolved specification. Matching names or values alone is insufficient. A timer and a reading passage can share a font size but need different line heights. Check size, weight and line height together.
2. If a recurring role has no match, extend the nearest owning theme or component within scope. Keep one-off details local. Do not mirror the entire design token tree or change unrelated defaults to fit one use.
3. If the approved value cannot be expressed within scope, report the mismatch rather than silently choosing the nearest preset.

## Check consumers and states

Map domain state to presentation once. Never infer confirmation from a calendar color or recompute eligibility in a badge. Keep missing, busy, failed and valid states distinct.

Change shared defaults only for shared rules. Check other consumers before widening scope; keep one-off artwork and constrained layouts local. Repeated exceptions may warrant proposing a variant, not adopting it. Compare an intended consumer with an unaffected one, including relevant focus, contrast, overflow and motion behavior.

## Design exceptions

For a confirmed, non-obvious departure within an authorized edit, explain the constraint next to its implementation using the language's normal comment syntax. Ordinary layout choices and uses of existing variants need no marker. These are searchable project annotations, not Google syntax or lint directives.

- `@design-exception <aspect>: <reason>` applies only to the immediately following element, declaration, component or rule, even at the top of a file.
- `@design-exception-file <aspect>: <reason>` belongs in the file header before code and applies only when the stated constraint spans that file. Prefer the local form otherwise.

Use one marker per aspect. Choose a short English identifier such as `color`, `typography`, `density`, `layout`, `spacing`, `shape`, `elevation`, `motion` or `interaction`, never `all` or `*`. Explain the actual need in the project's language, for example `@design-exception color: The print proof must reproduce the vendor's two inks.` A generic preference, unfinished fix or historical accident is not a reason.

Do not retrofit unrelated comments or create an exception register. If intent is unconfirmed, flag the question instead of annotating it as approved.
