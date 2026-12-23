# Lastshot

Plan software changes, design workflows, and run verified work on Lastshot Platform.

## Install and connect

```sh
claude plugin marketplace add the-open-engine/lastshot
claude plugin install lastshot@the-open-engine
```

Start a new session after installation and authorize the Lastshot MCP connection.
In Claude chat or Cowork, add this repository under Customize > Plugins > Add marketplace,
then connect the bundled connector from its Connectors tab.

The package includes the run, planning and graph-design skills. To start a run over MCP,
request execution and supply the exact repository commit. Enter provider credentials only
in Platform. Use the Lastshot CLI for local history initialization and stacks.

See the [installation and upgrade guide](https://the-open-engine.github.io/lastshot/current/guides/plugins/) for client setup.
The package connects to https://api.app.lastshot.sh/mcp. Platform processes the task data sent through
that connection under its [privacy notice](https://app.lastshot.sh/legal/privacy) and
[terms](https://app.lastshot.sh/legal/terms). [Support](https://github.com/the-open-engine/lastshot/issues).
