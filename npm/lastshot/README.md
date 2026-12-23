# `@the-open-engine-company/lastshot`

Lastshot runs coding agents through graphs you define for implementation, review and delivery.
This npm package verifies the native release archive against `SHA256SUMS` and installs it for
the current host. Supported hosts are Linux and macOS on x64 or arm64, and Windows on x64.
Other hosts report `UNSUPPORTED_LASTSHOT_HOST`.

```sh
npm install --global @the-open-engine-company/lastshot
```

[Documentation and CLI reference](https://lastshot.sh/docs/) · [Product site](https://lastshot.sh/?utm_source=npm&utm_medium=readme&utm_campaign=lastshot)

## Agent skills

The installer includes `lastshot`, `lastshot-memory-init`, `lastshot-graph-design` and `lastshot-plan`.
Codex, GitHub Copilot, Pi and Antigravity use `$HOME/.agents/skills/<name>/SKILL.md`. Claude Code uses
`${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/<name>/SKILL.md`. If set, `CLAUDE_CONFIG_DIR` must be absolute.
Reinstalling refreshes managed copies. A local edit or conflicting file stops installation and the
error identifies the path.

To install or update just the executables, set `LASTSHOT_SKIP_SKILLS` to exactly `1`.

```sh
LASTSHOT_SKIP_SKILLS=1 npm install --global @the-open-engine-company/lastshot
LASTSHOT_SKIP_SKILLS=1 lastshot update
```

Export the setting to keep it across installs. Existing skills stay in place. npm 7 and later
leave managed skills on uninstall. Remove their directories manually after checking for local edits.
