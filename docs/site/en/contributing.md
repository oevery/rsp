# Maintainer guide

Run repository commands through `mise exec --`. The [test guide](https://github.com/oevery/rsp/blob/main/tests/README.md) owns tool setup, offline caches and code, package and Skill verification. Installation and publication use the identity in `package.json`; maintainer tooling does not change the consumer Node.js requirement.

## Checks and workflow entries

`.github/xova.json` declares RSP checks, installation and Cloudflare settings. Pin both workflow calls and the `.release-it.json` preset to the same full Xova Actions commit SHA after its remote CI passes.

| Entry | Trigger | Behavior |
| --- | --- | --- |
| CI (`ci.yml`) | Push to `main`, pull request or manual run | Shared `ci.yml` runs source checks, then checks, builds and uploads the site. Changes confined to `docs.paths` use doctor, lint and workflow tests for the source check. CI cannot publish or deploy. |
| Publish (`publish.yml`) | Push a `v*` tag | Shared `tag.yml` verifies the final commit and builds the site before publishing npm, creating the GitHub Release and deploying eligible stable docs. |

`release:check` builds the CLI, checks types and lint, runs code/package tests, validates native task schemas, scans Skill security and checks documentation. Schema validation is offline: it starts no containers, agents or judges. CI explicitly permits network access for temporary npm installation consumers through `RSP_INSTALL_ALLOW_NETWORK=1`; local checks use the offline cache by default. This flag grants no model-execution or publication authority.

`setup.cache` keys pnpm and npm downloads by `pnpm-lock.yaml` and uv downloads by `tests/skills/uv.lock`. `artifact.cache` selects only pnpm. Cache hits do not skip locked installation or verification.

Useful local checks after installing locked dependencies:

```sh
mise exec -- pnpm release:check
mise exec -- pnpm docs:build
mise exec -- pnpm test:pack
```

`test:pack` requires built CLI artifacts. It packs once with npm when `TARBALL` is absent. When supplied an absolute `TARBALL` path, it consumes that archive directly and checks shipped files, installed CLI behavior, Skill resources, customization protection and project updates. It never repacks that candidate. After lockfile changes, also validate a frozen installation and checks in a fresh checkout; an existing `node_modules` can conceal an incomplete dependency graph.

A subprocess timeout or signal termination fails package verification, including commands expected to reject invalid input.

## Final candidates and publication

### Native release-it entry

`.release-it.json` is the single local release configuration. `package.json`
pins release-it and its official Conventional Changelog plugin. Together they update
the selected version and `CHANGELOG.md`. The maintainer tools require Node ^22.22.2, ^24.15.0
or >=26; the published CLI's Node requirement remains unchanged.

`CHANGELOG.md` is the single version-history source. The documentation site
includes it directly on its [changelog page](./changelog.md). The tag workflow
requires one nonempty section for the target version and uses it for the GitHub Release.
Upgrade procedures, compatibility and validation limits belong in migration
guides; review the generated breaking-change notes against those instructions.

Commit the reviewed source, release tooling and migration guides first.
Leave the package version and next CHANGELOG entry unchanged
until release-it runs. From a clean `main` with an upstream, preview the target
version:

Replace `<version>` with the explicitly selected target, for example `4.0.0`.

```sh
RSP_RELEASE_VERSION='<version>'
mise exec -- pnpm release "$RSP_RELEASE_VERSION" --ci --dry-run
```

Only after explicit commit/tag/push/release authorization, omit `--dry-run`.
Local release-it updates the package version and CHANGELOG, commits, tags and
pushes. **Pushing the tag starts Publish.** Do not create the GitHub Release
locally. The preset needs Git push access but no local GitHub API token.

Generation preserves existing historical CHANGELOG entries. Dry runs skip writes and
ordinary hooks, so they are previews, not test evidence.

Prepare any required migration material before running release-it. Validate the intended version in an isolated candidate without precommitting generated release changes. A candidate may include necessary code and documentation; it need not be a version-only commit. Ordinary CI optimization, a release commit title or successful parent CI never exempts the final candidate from product checks.

In the isolated checkout, run `mise exec -- pnpm install --offline --frozen-lockfile`
against a populated pnpm store to create its own dependency directory. Reuse download
caches, not a symlink to another checkout's `node_modules`. If the store is incomplete,
report the missing cache and populate it only with network installation authorization.

### Tag workflow

Publish reuses successful full CI for the exact tag SHA and project configuration. Missing evidence, a docs-only result or a recoverable lookup failure triggers full checks. Invalid lookup inputs block publication. After verification, the workflow builds and uploads the static site for that commit.

The publisher checks the tag, repository, package version and changelog. It runs `pnpm build`, packs with npm lifecycle scripts disabled and passes the absolute `TARBALL` path to `pnpm test:pack`. It rechecks the source and digest before publishing those same bytes. Only then does it create the GitHub Release.

Configure npm Trusted Publishing for repository `oevery/rsp`, workflow `publish.yml` and environment `npm-publish`. Keep `package.json.repository` consistent with that identity. Configure the `npm-publish` and `docs-production` environments with suitable approval and `v*` tag restrictions. Cloudflare deployment needs `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, supplied by the documentation environment or the repository secrets forwarded by the thin entries. Code and documentation checks receive neither deployment credentials nor write permissions.

The `docs-production` deployment gate checks `latest-stable` before deploying the verified artifact from that run. Prereleases and superseded releases do not replace production docs. `wrangler.jsonc` selects the Worker and asset directory. Local `docs:deploy` requires separate authorization.

## Recover after npm succeeds

Check the npm job summary and `publication-result.json` for the version, tag, source SHA and tarball SHA-256. If the receipt is missing or publication is uncertain, verify the npm logs, registry and provenance first. **Do not rerun npm or the entire workflow to repair a later step.**

- **Receipt upload failed after npm published:** The npm job can fail and skip both the Release and deployment. Do not select **Re-run failed jobs**: it would retry npm. Confirm the published package, version and tag SHA. With release authorization, manually create only the missing GitHub Release against the existing tag, using that version’s section from the tagged `CHANGELOG.md` and the correct prerelease flag. Stop if an existing Release conflicts. If the latest stable docs still need deployment, arrange a separately authorized docs-only deployment from the same SHA.
- **GitHub Release failed:** If the npm job succeeded, rerun only the failed Release job in the original tag run. Resume a matching draft; stop on a conflicting Release.
- **Only deployment failed:** Choose **Re-run failed jobs** in the original tag run while the verified artifact is available. The latest-stable gate still applies.
- **Site artifact expired:** Confirm the stable tag and exact SHA. Arrange a separately authorized docs-only rebuild and deployment from that SHA in one run, without invoking Publish.

Local checks and toolkit CI establish only their tested boundaries. Consumer-hosted CI, npm OIDC, publication and Cloudflare recovery/deployment require their own evidence and authorization.
