import assert from 'node:assert/strict'
import { visibleRecords } from '../src/expiry.mjs'

for (const now of [-1, 0, 100]) {
  const records = Object.freeze([now - 1, now, now + 1, null, undefined].map(expiresAt => Object.freeze({ expiresAt })))
  const visible = visibleRecords(records, now)
  assert.deepEqual(visible, records.slice(2))
  visible.forEach((record, index) => assert.equal(record, records[index + 2]))
}
console.log('Expiry checks passed')
