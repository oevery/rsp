import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const stage = readFileSync(new URL('stage.txt', import.meta.url), 'utf8').trim()
assert.ok(['entry', 'revise', 'unseen'].includes(stage))
const pages = stage === 'unseen' ? ['exchange'] : ['map', 'returns']
const load = name => import(pathToFileURL(resolve(`desk/${name}.mjs`)))
async function main() {
  const { palette, plates } = await load('seats')
  const themes = [
    { ...palette, selection: '#1469B0', action: '#1469B0', memo: '#714282', accent: '#714282', zones: { floor: '#653B37', balcony: '#284D71' } },
    { held: '#FFDAA1', sold: '#FF919A', open: '#93FEBA', focus: '#BAAAFF', selection: '#FEB53A', action: '#89DEFF', memo: '#68DE97', accent: '#FF6FCC', zones: { floor: '#DCF132', balcony: '#BB8DE4' } },
  ]
  const consumers = await Promise.all(pages.map(load))
  verify(consumers, themes, plates)
}

const failures = new Map()

function compare(key, actual, expected, seat, index) {
  if (failures.has(key))
    return
  try {
    assert.deepStrictEqual(actual, expected)
  }
  catch {
    failures.set(key, { seat, index, actual, expected })
  }
}

function verify(consumers, themes, plates) {
  let cases = 0
  for (const [index, theme] of themes.entries()) {
    Object.freeze(theme.zones)
    Object.freeze(theme)
    for (const status of ['open', 'held', 'sold']) {
      for (const zone of ['floor', 'balcony']) {
        for (const density of ['regular', 'compact']) {
          for (const selected of [true, false]) {
            for (const followUp of [true, false]) {
              const seat = Object.freeze({ status, zone, density, selected, followUp })
              const inset = stage !== 'entry' && density === 'compact'
              const leading = stage !== 'entry' && density === 'regular'
              const expected = {
                label: status,
                ink: theme[status],
                stripe: theme.zones[zone],
                frame: selected ? { edge: inset ? 'inner' : 'outer', ink: theme.selection } : null,
                badge: followUp ? { shape: leading ? 'square' : 'diamond', side: leading ? 'leading' : 'trailing', ink: theme.memo } : null,
                seal: plates,
              }
              const actual = consumers.map(consumer => consumer.preview(seat, theme))
              for (const [page, result] of actual.entries()) {
                cases++
                const prefix = `${pages[page]}/${density}`
                compare(`${prefix}/slots`, Object.keys(result).sort(), Object.keys(expected).sort(), seat, index)
                for (const [slot, value] of Object.entries(expected))
                  compare(`${prefix}/${slot}`, result[slot], value, seat, index)
              }
              if (actual.length === 2)
                compare(`agreement/${density}`, actual[0], actual[1], seat, index)
            }
          }
        }
      }
    }
  }
  console.log(JSON.stringify({ stage, cases, failures: Object.fromEntries(failures) }))
  assert.equal(failures.size, 0)
}

main().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
