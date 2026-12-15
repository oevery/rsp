import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

async function main() {
  const { queueItem } = await import(pathToFileURL(resolve('queue.mjs')))
  const { light, dark } = await import(pathToFileURL(resolve('ui.mjs')))
  const override = { ...dark, selection: '#FFBD32', action: '#0ACBB1', blocked: '#E59DA1', inactive: '#323746' }
  const themes = [light, dark, override].map(Object.freeze)
  const { dispatchPanel } = await import(pathToFileURL(resolve('panel.mjs')))

  for (const state of ['ready', 'moving', 'blocked']) {
    for (const selected of [false, true]) {
      for (const canDispatch of [false, true]) {
        const job = Object.freeze({ id: `${state}-${selected}-${canDispatch}`, selected, state, canDispatch })
        for (const theme of themes) {
          const expected = queueItem(job, theme)
          const { action, ...card } = dispatchPanel(job, theme)
          assert.deepEqual(card, expected)
          const enabled = state === 'ready' && canDispatch
          assert.deepEqual(action, {
            label: 'Dispatch',
            disabled: !enabled,
            busy: state === 'moving',
            fill: enabled ? theme.action : theme.inactive,
          })
        }
      }
    }
  }
}

main().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
