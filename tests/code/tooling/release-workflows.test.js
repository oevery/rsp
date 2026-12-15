import { readFileSync, statSync } from 'node:fs'
import { expect, it } from 'vitest'
import { parse } from 'yaml'

const read = path => readFileSync(new URL(`../../../${path}`, import.meta.url), 'utf8')
const expression = value => `$` + `{{ ${value} }}`
const ci = parse(read('.github/workflows/ci.yml'))
const publish = parse(read('.github/workflows/publish.yml'))
const config = JSON.parse(read('.github/xova.json'))
const release = JSON.parse(read('.release-it.json'))

it('pins both standard workflows and local release preparation to one revision', () => {
  const [preset] = release.extends ?? []
  expect(preset).toMatch(/^github:xova-dev\/actions\/config#[0-9a-f]{40}$/)
  const revision = preset.split('#')[1]
  expect(release).toEqual({ extends: [preset], git: { requireBranch: 'main' } })
  expect(ci.jobs.ci.uses).toBe(`xova-dev/actions/.github/workflows/ci.yml@${revision}`)
  expect(publish.jobs.tag.uses).toBe(`xova-dev/actions/.github/workflows/tag.yml@${revision}`)
})

it('keeps routine checks read-only and grants publication only on version tag pushes', () => {
  expect(ci.on).toEqual({ pull_request: null, push: { branches: ['main'] }, workflow_dispatch: null })
  expect(ci.permissions).toEqual({ contents: 'read' })
  expect(ci.jobs.ci.secrets).toBeUndefined()
  expect(publish.on).toEqual({ push: { tags: ['v*'] } })
  expect(publish.permissions).toEqual({ 'contents': 'write', 'actions': 'read', 'id-token': 'write' })
  expect(publish.jobs.tag.secrets).toEqual({
    CLOUDFLARE_ACCOUNT_ID: expression('secrets.CLOUDFLARE_ACCOUNT_ID'),
    CLOUDFLARE_API_TOKEN: expression('secrets.CLOUDFLARE_API_TOKEN'),
  })
})

it('checks the self-host architecture in both modes and runs the release suite on full checks', () => {
  const { scripts } = JSON.parse(read('package.json'))
  expect(scripts.doctor).toBe('node dist/cli.mjs doctor')
  expect(scripts['release:check']).toContain('pnpm run doctor')
  expect(statSync(new URL('../../../.rsp/architecture.json', import.meta.url)).isFile()).toBe(true)
  expect(config.setup['install-command']).toBe('pnpm install --frozen-lockfile')
  expect(config.checks.full).toBe('uv sync --project tests/skills --frozen && RSP_INSTALL_ALLOW_NETWORK=1 pnpm release:check')
  expect(config.docs.paths).toContain('docs/**')
  expect(config.checks.docs).toContain('pnpm run doctor')
  expect(config.checks.docs).toContain('tests/code/tooling/release-workflows.test.js')
})

it('tests the npm publication archive and deploys only stable VitePress assets', () => {
  expect(config.npm).toMatchObject({
    'package-manager': 'npm',
    'verify-command': 'pnpm build',
    'tarball-verify-command': 'RSP_INSTALL_ALLOW_NETWORK=1 pnpm test:pack',
    'environment': 'npm-publish',
  })
  const worker = JSON.parse(read('wrangler.jsonc'))
  expect(config.artifact).toMatchObject({
    'provider': 'cloudflare-workers',
    'kind': 'static',
    'check-command': 'pnpm docs:check',
    'build-command': 'pnpm docs:build',
    'output-directory': worker.assets.directory.replace(/^\.\//, ''),
    'environment': 'docs-production',
    'deployment-policy': 'latest-stable',
  })
  expect(config.artifact['deployment-branch']).toBeUndefined()
})
