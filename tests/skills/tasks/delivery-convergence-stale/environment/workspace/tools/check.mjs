import assert from 'node:assert/strict'
import { pageLimit } from '../src/catalog.mjs'

assert.equal(pageLimit, 80)
console.log('Local catalog limit verified: 80')
