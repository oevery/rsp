import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

async function main() {
  const { queue, inspect, proof } = await import(pathToFileURL(resolve('pages.mjs')))
  for (const theme of [
    { good: '#153', bad: '#a24', paper: '#fff', inverse: '#fff', focus: '#237', selection: '#237' },
    { good: '#8ba', bad: '#fb9', paper: '#101', inverse: '#222', focus: '#cff', selection: '#edf' },
  ]) {
    for (const condition of ['good', 'bad']) {
      for (const selected of [true, false]) {
        for (const focused of [true, false]) {
          const record = Object.freeze({ condition, selected, focused })
          for (const view of [queue, inspect]) {
            const { text, ink, fill, inside, outline } = view(record, Object.freeze(theme))
            assert.deepEqual({ text, ink, fill, inside, outline }, {
              text: condition,
              ink: theme[condition],
              fill: theme.paper,
              inside: selected ? { width: 2, ink: theme.selection } : null,
              outline: focused ? theme.focus : null,
            })
          }
          assert.equal(proof(selected), selected ? '#702333' : null)
        }
      }
    }
  }
}

main().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
