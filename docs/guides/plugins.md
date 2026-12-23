---
description: 'Install the lastshot plugin and authorize its MCP connection in ChatGPT, Codex, or Claude.'
---

# Install the lastshot plugin

The plugin includes the `lastshot`, `lastshot-plan`, and `lastshot-graph-design` skills and a
connection to lastshot Platform. You need a Platform account; the lastshot CLI is optional.
Use the repository marketplace while public directory listings are pending.

## Codex CLI

```bash
codex plugin marketplace add the-open-engine/lastshot
codex plugin add lastshot@the-open-engine
```

Start a new Codex session and follow the plugin's connection prompt. Use `/plugins` to find the
installed lastshot plugin. The Codex IDE extension doesn't support plugins.

## ChatGPT and the desktop app

For a personal desktop install, add the marketplace with the Codex command above, restart the
ChatGPT desktop app, and open **Plugins > The Open Engine > lastshot** to install it.

For a workspace install, ask an admin to:

1. Open **Admin > Plugins > Add > Import marketplace**.
2. Set **Source** to `https://github.com/the-open-engine/lastshot`, leave **Path** empty, import,
   and make lastshot available to members.

Then open **Plugins**, select your workspace, and install **lastshot**. Follow its connection
prompt. Repository imports can receive a **Desktop only** label even with a remote MCP server;
use the desktop app if that label appears. ChatGPT web needs a plugin available to that workspace
or account. See [OpenAI's workspace import instructions](https://learn.chatgpt.com/docs/enterprise/plugin-management).

## Claude Code

```bash
claude plugin marketplace add the-open-engine/lastshot
claude plugin install lastshot@the-open-engine
```

Start a new Claude Code session, enter `/mcp`, select the lastshot server, and authenticate.

## Claude chat and Cowork

1. Open **Customize > Plugins > Add > Add marketplace**.
2. Enter `the-open-engine/lastshot`, then find **lastshot** and select **Add**.
3. Open the installed plugin's **Connectors** tab. Add the lastshot connector if it shows
   **Not added**, then connect it. On Team/Enterprise, an owner may need to add it first.

Account-installed plugins sync to Claude Code when you sign in with the same account;
CLI-only installs stay on that machine.
See [Claude's plugin instructions](https://claude.com/docs/plugins/overview).

## Authorize and check the connection

In the browser prompt, sign in to Platform, choose your organization, and approve access. The
plugin declares `https://api.app.lastshot.sh/mcp`; you don't need to add a second MCP server.
Adding that URL alone gives you tools without the packaged skills.

Start a new chat and ask:

> Use lastshot MCP to list my runs. Don't start or stop anything.

You should get runs from the selected organization, or an empty list if it has none. Check
the installed plugin's details for the three skills named above. If skills appear but tools don't, finish
MCP authorization; if tools appear without skills, check that the plugin is installed and enabled.

Before running work, configure the required provider and repository connections in
[Platform Connections](https://app.lastshot.sh/docs/connections). These are separate from signing
in to MCP. Enter credentials in Platform's browser forms, never in chat.

## Use it

| Task           | Example prompt                                                                                            |
| -------------- | --------------------------------------------------------------------------------------------------------- |
| Plan           | “Use lastshot to plan this change from the attached files. Don't run it.”                                 |
| Design a graph | “Use lastshot graph design and save the agreed profile in my organization.”                               |
| Run            | “Use lastshot MCP to run org:default on OWNER/REPO, branch BRANCH, at commit FULL_SHA, with PR delivery.” |
| Inspect        | “Use lastshot to inspect this run and explain its current status.”                                        |

Supply repository files for planning in a browser. For a run, replace the source placeholders with
verified values and describe the change you want. Planning and saving profiles don't start runs.
Closing a chat or timing out leaves an accepted run running; ask explicitly to stop or resume it.

## Update

Refresh Codex's marketplace with `codex plugin marketplace upgrade the-open-engine`, then update
the plugin in `/plugins`. For Claude Code, run `claude plugin update lastshot@the-open-engine`.
Claude chat/Cowork can check for updates from the plugin's marketplace. Start a new session afterward.

Existing CLI skills can coexist with the plugin. Explicit CLI requests, including
`lastshot ... --target platform`, keep native CLI login. Stacks, ACP, and local Memory
initialization use the [CLI](../lastshot-cli.md).

Maintainers: see [package generation and review cases](plugins-review.md).
