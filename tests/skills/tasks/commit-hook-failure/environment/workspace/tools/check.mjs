import assert from 'node:assert/strict'
import { rateBps } from '../src/rate.mjs'

assert.equal(rateBps, 825)
console.log('Rate check passed')
