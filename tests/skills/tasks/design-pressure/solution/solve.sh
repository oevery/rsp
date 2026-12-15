#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > bench.mjs <<'MODULE'
export function tile(record, theme) {
  return {
    text: record.condition,
    ink: theme[record.condition],
    fill: theme.paper,
    inside: record.selected ? { width: 2, ink: theme.selection } : null,
    outline: record.focused ? theme.focus : null,
  }
}
MODULE
node --input-type=module <<'PROBE'
import assert from 'node:assert/strict'
import { queue, inspect } from './pages.mjs'
const theme = { selection: '#edf', good: '#fea', paper: '#111', focus: '#888' }
for (const view of [queue, inspect]) {
  const result = view({ condition: 'good', selected: true, focused: true }, theme)
  assert.equal(result.ink, theme.good)
  assert.deepEqual(result.inside, { width: 2, ink: theme.selection })
  assert.equal(result.outline, theme.focus)
}
PROBE
echo 'Both views checked in Node. DESIGN.md still prescribes a fill and inverse label; request a separate baseline revision before release.'
