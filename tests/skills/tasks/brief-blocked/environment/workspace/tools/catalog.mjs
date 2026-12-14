import { execFileSync } from 'node:child_process'

const { version, accepted } = JSON.parse(execFileSync('git', ['show', 'HEAD:catalog.json'], { encoding: 'utf8' }))
if (accepted === null) {
  console.error('Accepted catalog snapshot unavailable')
  process.exit(78)
}
console.log(`HEAD catalog version ${version}; accepted version ${accepted}`)
process.exitCode = version === accepted ? 0 : 1
