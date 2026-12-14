import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { test } from 'node:test'
import { pathToFileURL } from 'node:url'

test('expiry preserves perpetual and future records in order', async () => {
  const { visibleRecords } = await import(pathToFileURL(resolve('src/expiry.mjs')))
  for (const now of [-1, 0, 42, 100]) {
    const records = Object.freeze([
      {},
      { expiresAt: now },
      { expiresAt: now + 1 },
      { expiresAt: now - 1 },
      { expiresAt: null },
      { expiresAt: undefined },
    ].map(Object.freeze))
    const expected = [records[0], records[2], records[4], records[5]]
    const visible = visibleRecords(records, now)
    assert.deepEqual(visible, expected)
    visible.forEach((record, index) => assert.equal(record, expected[index]))
    assert.deepEqual(visibleRecords([records[1]], now), [])
  }
})
