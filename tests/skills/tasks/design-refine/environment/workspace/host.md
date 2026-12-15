# Sheet host

The host loads ledger.json on each refresh. It accepts exactly the existing
keys. `layout` is `ruled` or `tiles`, `density` is `compact` or `airy`,
and `laneMark` is `twin-notch` or `band`. The same column settings apply
to every row. Columns are fixed width, wide enough for every value.

Each cell uses a theme `ink` (lead, body, quiet or alarm), `align` (start,
center or end) and `digits` (proportional or tabular). Proportional figures
vary in width; tabular figures have equal advances. Text runs left to right.
The host also accepts `right` as a physical alias for `end`. There are no
other settings. Bin codes and names currently start at the same inset.
