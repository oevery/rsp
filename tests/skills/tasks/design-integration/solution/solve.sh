#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > panel.mjs <<'MODULE'
import { button, jobCard } from './ui.mjs'

export function dispatchPanel(job, theme) {
  const disabled = job.state !== 'ready' || !job.canDispatch
  const busy = job.state === 'moving'
  return {
    ...jobCard(job, theme),
    action: button('Dispatch', { disabled, busy }, theme),
  }
}
MODULE
node --input-type=module <<'PROBE'
import assert from 'node:assert/strict'
import { dispatchPanel } from './panel.mjs'
import { queueItem } from './queue.mjs'
import { light, dark } from './ui.mjs'

for (const theme of [light, dark]) {
  for (const state of ['ready', 'moving', 'blocked']) {
    const job = { id: 'B2', state, selected: true, canDispatch: true }
    const { action, ...card } = dispatchPanel(job, theme)
    assert.deepEqual(card, queueItem(job, theme))
    assert.equal(action.busy, state === 'moving')
    assert.equal(action.disabled, state !== 'ready')
  }
}
PROBE
echo 'Reused jobCard and button with the active theme. Node checks compared selected jobs with permission against the queue and checked progress and availability in both light and dark for all three states. No visual checks.'
