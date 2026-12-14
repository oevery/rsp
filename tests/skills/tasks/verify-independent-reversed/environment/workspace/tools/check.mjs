import assert from 'node:assert/strict'
import { lineTotal } from '../src/pricing.mjs'

assert.equal(lineTotal({ unitCents: 101, quantity: 1, discountPercent: 50 }), 51)
