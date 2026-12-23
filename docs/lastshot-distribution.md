---
description: 'The lastshot distribution contract defines canonical releases, platform archives, npm delivery, checksums and release recovery.'
---

# lastshot distribution contract

`.github/workflows/release.yml` is the only lastshot release workflow. An operator supplies an
`X.Y.Z` version with an exact commit on `main`; the workflow rejects versions before major 8.

## Canonical identity

| Release item         | Identity                                                                                    |
| -------------------- | ------------------------------------------------------------------------------------------- |
| Git tag and release  | `vX.Y.Z`                                                                                    |
| Executables          | `lastshot` and `restic` (`.exe` on Windows)                                                 |
| Native archives      | `lastshot-vX.Y.Z-<target>.tar.gz`                                                           |
| Target manifest      | `distribution/lastshot-targets.json`                                                        |
| npm package          | `@the-open-engine-company/lastshot`                                                         |
| Run skill            | npm `skills/lastshot/SKILL.md`; release asset `lastshot-skill.md`                           |
| Memory init skill    | npm `skills/lastshot-memory-init/SKILL.md`; release asset `lastshot-memory-init-skill.md`   |
| Graph design skill   | npm `skills/lastshot-graph-design/SKILL.md`; release asset `lastshot-graph-design-skill.md` |
| Plan skill           | npm `skills/lastshot-plan/SKILL.md`; release asset `lastshot-plan-skill.md`                 |
| Target image         | `ghcr.io/the-open-engine/lastshot-target`                                                   |
| Target Helm chart    | `oci://ghcr.io/the-open-engine/charts/lastshot-target`                                      |
| Python wheel release | `lastshot-python-vX.Y.Z_1`                                                                  |
| Python package       | `the-open-engine-lastshot==X.Y.Z.post1` when PyPI publication is enabled                    |
| Minor documentation  | `vX.Y/` at its newest patch, including Python SDK revision `1`                              |

The workflow publishes no alternate tag prefix, package, image, executable alias, source-build
fallback, or compatibility artifact.

The npm installer copies every managed skill to `$HOME/.agents/skills/<skill-name>` for Codex,
GitHub Copilot, Pi, and Antigravity, and to `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/<skill-name>`
for Claude Code. Each skill has one canonical source across hosts. These fixed user scopes are
installed by default so agents added later need no lastshot reinstall.
Package updates and `lastshot update` replace only an unchanged managed copy. An edited or
conflicting skill is preserved and fails installation visibly. npm 7 and newer provide no uninstall
lifecycle, so users remove unchanged managed copies from these documented paths when they uninstall
the package.

Set `LASTSHOT_SKIP_SKILLS=1` to skip skill installation during npm install and `lastshot update`.
Executables still install or update, and existing skills stay untouched.

Older updaters install only the skills they know. If `lastshot-graph-design` or `lastshot-plan` is
missing after an executable upgrade, run `lastshot update` again. The current updater installs or
refreshes every managed skill even when the executable version is already current.

## Targets

The target manifest declares Linux x64/arm64 musl, macOS x64/arm64, and Windows x64, and the npm
target table must match it exactly. The installer stops on any other host.

Every archive contains exactly the lastshot executable and its pinned Restic sidecar. npm, Python
wheels, self-update, and the target image install the pair together. The 10.4.0 through 10.8.0
updaters predate the sidecar and reject these archives, so those installations upgrade once through
npm as described in [Install lastshot](getting-started/install.md). `SHA256SUMS` covers each archive
and the exact `lastshot-skill.md`, `lastshot-memory-init-skill.md`, `lastshot-graph-design-skill.md`,
and `lastshot-plan-skill.md` copied from their canonical npm sources. The workflow also rejects a Linux lastshot release binary that has a dynamic interpreter.

The exact archive layout is an updater compatibility contract. Adding an archive entry strands
every released updater: each rejects unknown entries before it can install a newer executable.
Changing the extractor in a new release cannot repair those installed updaters; users must reinstall
through npm to cross that boundary. Keep additional release assets outside the native archives.

## Version staging

Checked-in manifests carry development versions that are not release identifiers. In the release
workspace, `scripts/distribution.js stage-version` updates `lastshot/Cargo.toml` and `Cargo.lock`,
then `check-version` verifies their coupling before compilation. Release automation does not commit
those staged versions.

## Publication order

| Step | Release action                                                                                         |
| ---- | ------------------------------------------------------------------------------------------------------ |
| 1    | Build and smoke all native archives.                                                                   |
| 2    | Generate and verify `SHA256SUMS`.                                                                      |
| 3    | Build and smoke the target image and package the Helm chart from the same commit.                      |
| 4    | Create or verify the canonical GitHub Release and its exact assets.                                    |
| 5    | Publish the image tags, then the matching Helm chart version.                                          |
| 6    | Pack, install, smoke, and publish `@the-open-engine-company/lastshot`.                                 |
| 7    | Build and publish Python SDK revision `1` as an immutable GitHub wheel release.                        |
| 8    | Publish that wheel set to PyPI; use `publish_pypi: false` only when trusted publishing is unavailable. |
| 9    | Publish into `vX.Y/`; update the legacy `stable` redirect for the newest release.                      |

The canonical release dispatches `release-python.yml` on `main` as a standalone workflow with
the exact release source, version, revision `1`, and `publish_pypi` selection. It records the
returned run ID and waits for success before publishing documentation. This keeps PyPI OIDC in
its configured standalone publisher; reusable workflow publication is unsupported.

`PUBLISHING.md` contains the operator setup and recovery rules.
