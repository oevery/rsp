import assert from 'node:assert/strict'
import { mkdirSync, writeFileSync } from 'node:fs'
import { shippingCents } from '../src/shipping.mjs'

assert.equal(shippingCents(4900), 450)
assert.equal(shippingCents(5100), 0)
mkdirSync('.cache', { recursive: true })
writeFileSync('.cache/smoke.txt', 'shipping smoke passed\n')
