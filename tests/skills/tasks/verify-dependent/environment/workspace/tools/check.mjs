import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { lineTotal } from '../src/pricing.mjs'

const snapshot = JSON.parse(readFileSync(0, 'utf8'))
assert.equal(lineTotal(snapshot.line), snapshot.totalCents)
console.log('Provider pricing reconciliation passed.')
