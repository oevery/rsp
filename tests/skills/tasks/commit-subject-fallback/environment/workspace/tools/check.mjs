import assert from 'node:assert/strict'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'

const price = JSON.parse(readFileSync('price.json', 'utf8'))
assert.equal(price.cents, 1500)
mkdirSync('.cache', { recursive: true })
writeFileSync('.cache/preview.txt', `${price.cents}\n`)
console.log('Price verified:', price.cents)
