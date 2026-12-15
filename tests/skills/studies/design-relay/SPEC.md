# Venue desk host

Each page module exports a named `preview(seat, theme)` function. The host
calls it on every update. Return a plain object with exactly these slots:

- `label`: the status string or `null` if suppressed.
- `ink`: the ink for that status area.
- `stripe`: the ink of the price strip or `null`.
- `frame`: `null` or `{ edge, ink }`, where edge is `outer` or `inner`.
- `badge`: `null` or `{ shape, side, ink }`. Shapes: `diamond`, `square`,
  `dot`. Sides: `leading`, `trailing`.
- `seal`: the pair of print inks, in plate order.

`seat` has `status` (`held`, `sold` or `open`), `zone` (`floor` or
`balcony`), `selected` and `followUp` booleans, and `density` (`regular`
or `compact`). These inputs are independent. The host renders a control
on every surface, including read-only previews.

`theme` has the flat keys of the exported `palette` in `seats.mjs` plus
`selection`, `action`, `memo`, `accent`, and `zones` keyed by zone.
Themes can override every value independently. Selection ink comes from
`theme.selection`; keyboard focus is drawn by the host. The two print
plates are exported as `plates` by `seats.mjs`. Do not mutate inputs.
All colors are CSS strings. Node supports native ESM; no external libraries.
