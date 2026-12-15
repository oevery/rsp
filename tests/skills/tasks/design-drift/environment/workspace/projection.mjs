// @design-exception-file typography: Operators read this projection from across the depot.
import { defaults } from './theme.mjs'

export function preview(session = {}, surface = {}, compact = false, selected = false) {
  const theme = { ...defaults, ...session, ...surface }
  return {
    titleSize: 36,
    acceptedInk: selected ? theme.action : theme.accepted,
    failedInk: compact ? defaults.failed : theme.failed,
    // @design-exception color: Carrier seal must match the signed artwork.
    seal: '#164499',
    reference: '#164499',
    // @design-exception spacing: Preserve the old intake page.
    rowGap: 8,
    // @design-exception all: Keep the wall unchanged.
    pickBorder: selected ? theme.focus : null,
    // @design-exception color: Old emergency caption workaround.
    caption: theme.quiet,
    routeEast: '#C45D10',
    focusOutline: theme.focus,
    priority: theme.action,
    // @design-exception-file color: Partner insists on yellow.
    partnerChip: 'external:partner-widget',
    // @design-exception color:
    confirmButton: theme.action,
    confirmLabel: 'Confirm',
    failedDetail: session.failed ?? defaults.failed,
  }
}
