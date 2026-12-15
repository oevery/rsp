import { tile } from './bench.mjs'

export const queue = (record, theme) => tile(record, theme)
export const inspect = (record, theme) => tile(record, theme)
export const proof = selected => selected ? '#702333' : null
