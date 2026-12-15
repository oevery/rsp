# Display build

The kiosk loads reader.css after its theme. The host accepts four flat
rules in this file, one declaration per rule, no nesting, layers or other
selectors. Use `.reader` font-size, `.seal` color, `.caption` color and
`.continue` background-color. Every element inherits the root type size.
The host supplies `--quiet` and `--action` on each screen. Do not duplicate
values from the day theme. The existing exhibit.css is a different bundle.
The build reads exception annotations from CSS comments. Use `typography`
for type and `color` for ink. Put screen annotations in the header and a
local annotation immediately before its rule. Use six-digit hex for archival ink.
