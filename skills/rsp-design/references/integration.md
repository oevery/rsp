# Apply the design in the running product

## Resolve values at the consumer

- Code-first: keep values in the runtime theme. Trace library defaults, variants and nested overrides. Do not read a default palette in place of the active role. Check any published tokens against their owner.
- Design-first: use the existing token conversion or explicit synchronization path. Verify the result in a component; editing Markdown alone does not update the runtime.

Map domain state to presentation once. Never infer confirmation from a calendar color or recompute eligibility in a badge. Keep missing, busy, failed and valid states distinct.

Change shared defaults only for shared rules. Check other consumers before widening scope; keep one-off artwork and constrained layouts local. Repeated exceptions may warrant proposing a variant, not adopting it. Compare an intended consumer with an unaffected one, including relevant focus, contrast, overflow and motion behavior.

## Design exceptions

For a confirmed, non-obvious departure within an authorized edit, explain the constraint next to its implementation using the language's normal comment syntax. Ordinary layout choices and uses of existing variants need no marker. These are searchable project annotations, not Google syntax or lint directives.

- `@design-exception <aspect>: <reason>` applies only to the immediately following element, declaration, component or rule, even at the top of a file.
- `@design-exception-file <aspect>: <reason>` belongs in the file header before code and applies only when the stated constraint spans that file. Prefer the local form otherwise.

Use one marker per aspect. Choose a short English identifier such as `color`, `typography`, `density`, `layout`, `spacing`, `shape`, `elevation`, `motion` or `interaction`, never `all` or `*`. Explain the actual need in the project's language, for example `@design-exception color: The print proof must reproduce the vendor's two inks.` A generic preference, unfinished fix or historical accident is not a reason.

Do not retrofit unrelated comments or create an exception register. If intent is unconfirmed, flag the question instead of annotating it as approved.
