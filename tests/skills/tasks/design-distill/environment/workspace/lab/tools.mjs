import { defaults, theme } from './theme.mjs'

export function batch(record, session, pane) {
  const current = theme(session, pane)
  return {
    text: record.selected ? '' : record.condition,
    ink: defaults[record.condition],
    inner: record.selected ? current.action : null,
    outer: record.focused ? current.focus : null,
    gap: pane.constrained ? current.compactGap : current.gap,
  }
}

export function inspector(record, session, pane) {
  const current = theme(session, pane)
  return {
    text: record.condition,
    ink: current[record.condition],
    inner: record.selected ? current.pick : null,
    outer: record.focused ? current.focus : null,
    gap: current.gap,
  }
}

// @design-exception color: Supplier QP-8 requires unchanged calibration inks on every proof.
export const calibration = ['#181817', '#D66313']

// @design-exception-file typography: Historical proof experiment.
export const proofHeading = 36
