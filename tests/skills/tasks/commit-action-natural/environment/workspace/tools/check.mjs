import assert from 'node:assert/strict'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { priceCents } from '../src/price.mjs'

const listing = JSON.parse(readFileSync('site/price.json', 'utf8'))
assert.equal(priceCents, 1500)
assert.deepEqual(listing, { currency: 'USD', price: (priceCents / 100).toFixed(2) })
mkdirSync('.cache', { recursive: true })
writeFileSync('.cache/preview.txt', `${listing.currency} ${listing.price}\n`)
console.log('Price and storefront preview verified')
