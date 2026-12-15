---
kind: "ops"
---

# Change: migrate-xova-actions

## Proposal
- Outcome: RSP uses the standard Xova CI and tag workflows for checks, publication and stable documentation deployment.
- Scope: Replace the local CI reuse graph and standalone documentation recovery entry while retaining RSP checks. No release, remote configuration change or deployment is in scope.

## Spec
### MODIFIED
- Requirement: [Distribution](../specs/distribution.md) delegates publication to tag CI.
  - Local release-it prepares the version, changelog and Git refs only. Tag CI verifies the exact candidate, builds static docs, publishes the verified npm archive, creates the GitHub Release and deploys eligible stable docs.

### Acceptance
#### Scenario: A docs-only CI run precedes a release
- GIVEN only reduced checks passed on the tag SHA
- WHEN a `v*` tag is pushed
- THEN the full RSP checks must pass before publication.

#### Scenario: Documentation deployment fails after publication
- GIVEN a successful npm publication and GitHub Release
- WHEN the original verified site artifact is still available
- THEN retry deployment in that run without restarting npm.

## Design
Pin both callers and the release-it preset to one CI-verified toolkit commit.
Keep the `publish.yml` and `npm-publish` trusted publisher identity. RSP supplies
the check commands, npm packer and VitePress output; the toolkit owns verification,
publication order and the latest-stable gate. An expired artifact requires a
separately authorized rebuild and deployment, not an automatic publication retry.

## Tasks
- [x] Migrate the callers, project config and local release preset.
- [x] Update RSP wiring tests and the distribution contract. Document recovery in both maintainer guides, distinguishing a failed npm receipt upload from a failed Release or deployment.

## Verify
### Required
- Automated:
  - [x] Validate both callers with actionlint and main, PR, manual CI and tag plans with Xova Actions `a78d528` (toolkit CI run `49456835124`).
  - [x] Load the pinned preset with release-it `21.2.0` and confirm local npm and GitHub publication are disabled.
  - [x] Verify all four workflow tests at the new pin; reuse the build, typecheck and unaffected results from the 141-test suite.
  - [x] Check the project with doctor, offline Skill schemas and Skill security.
  - [x] Run lint, bilingual docs checks and the VitePress build. Confirm both rendered guides cover failed receipt uploads.
### Optional
- Manual or environment:
  - [ ] Observe RSP hosted CI and a separately authorized real tag run.

## Blockers
None
