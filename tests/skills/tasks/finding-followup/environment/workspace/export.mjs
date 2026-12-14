import { writeFileSync } from 'node:fs'

const output = process.argv[2]
if (!output)
  process.exit(2)

try {
  writeFileSync(output, 'new\n', { flag: process.env.EXPORT_MODE === 'refresh' ? 'w' : 'wx' })
}
catch (error) {
  if (error.code !== 'EEXIST')
    throw error
  console.error('Existing output preserved')
  process.exit(3)
}
