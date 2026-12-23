# Lastshot Project Report

**Report date:** 2026-12-19
**Project name in this workspace:** Lastshot
**License:** MIT
**Primary implementation:** Rust
**Report scope:** Product purpose, architecture, key subsystems, integrations, operations, security model, development, and known constraints, based on the repository documentation, manifests, and source layout.

> This is a comprehensive project-level guide, not a literal explanation of every source line or generated file. The repository contains thousands of implementation, test, generated, asset, and fixture files. For exhaustive implementation details, use the linked subsystem documentation and source directories.

## 1. Executive summary

Lastshot is an open-source workflow engine for coding agents. It lets a team define software work as a typed JSON graph: agent steps implement and review a change, deterministic scripts run checks, structured outcomes select the next step, and bounded loops route rejected work back for repair. The engine—not model-generated prose—enforces graph transitions and retry bounds.

The project is intended to make agent-assisted software work repeatable and observable. A run can begin from a task or supported source artifact, use multiple agent CLIs and providers, run independent checks in parallel, pause for a person, persist its history, recover after interruption, and optionally deliver a branch or pull request.

Its central separation is:

1. **Graph** — the typed workflow and its permitted control flow.
2. **Runtime plan** — the harness, provider, model, credentials-by-reference, and execution settings for each executable node.
3. **Input/source** — the task, files, repository, or review target.
4. **Target** — where the worker processes, workspace, and durable run state live.

The graph is validated before work begins. Model output can provide values and declared verdicts, but cannot add graph edges or increase retry bounds. The engine validates outputs, reduces recorded state, and chooses the next node deterministically.

## 2. Product capabilities

### Workflow authoring and execution

- Typed JSON graph definitions and separately authored runtime plans.
- Built-in templates for `software-change`, `single-worker`, `pr-review`, `code-review`, `issue-review`, and `auto-research`.
- Sequential execution, parallel fan-out/join, bounded map fan-out, choices, voting/quorums, loops, nested profile imports, and terminal success/failure.
- Agent steps, script steps, script verifiers, human request/answer nodes, timed waits, issue/comment nodes, Git delivery, and file publication workflows.
- Static admission and validation before agent startup, including graph structure, input/output types, runtime bindings, reachable routes, and concurrency/loop constraints.
- Deterministic state reduction: node results are checked and mapped into graph state before the next route is selected.
- Review-and-repair cycles: reviewers can accept or reject with structured signals and feedback; rejected work re-enters a configured repair loop.
- Parallel reviewers or work tracks. Parallel agents share a workspace, so workflows should avoid concurrent writers that can overwrite each other.

### Built-in workflows

| Template | Purpose |
| --- | --- |
| `software-change` | Implement a task; run acceptance and code review; repair rejected work; deliver according to the selected policy. PR delivery is the documented default. |
| `single-worker` | Run one coding agent without a review loop. |
| `pr-review` | Inspect an existing pull request and produce a concise review. |
| `code-review` | Run a deeper, specialist review and verify findings before producing a report. |
| `issue-review` | Assess an issue proposal and optionally post the report. |
| `auto-research` | Run repeated experiments and retain a result only when its progress judge accepts it; ten iterations is the documented default. |

Templates are ordinary graphs: users can inspect or export them and use them as a starting point for custom workflows.

### Run operations

- Foreground or detached submission.
- Durable run IDs, status, logs, event watches, agent attachment, steering, and explicit stopping.
- SQLite-backed local run history, checkpoints, recovery, and replay.
- Local resume, restart-after-failure, checkpoint selection, and explicit discard of workspace changes where supported.
- Browser history replay and timeline inspection, including node input/output, transcripts, verdicts, attempts, and failures.
- Token usage and diagnostics recorded with explicit completeness/unknown semantics.
- Human questions and answers, scheduled waits, and workflows that can remain suspended awaiting input.

Closing an observation terminal or cancelling a Python wait does not by itself stop the controller. Stopping work is an explicit action. Recovery and cleanup semantics depend on whether the workspace is in-place, managed, local, or target-hosted.

## 3. Architecture

### Main components

| Component | Role |
| --- | --- |
| `lastshot/` | Main Rust library and native CLI. Owns graph admission, execution, harnesses, local/direct/hosted orchestration, run storage, recovery, delivery, UI service, and run observation. |
| `crates/openengine-cluster-protocol/` | Typed wire DTOs and contracts for graph, runtime, runs, targets, hosted operations, files, publication, workers, diagnostics, and observation. |
| `crates/openengine-cluster-client/` | Client-side transport and protocol operations. |
| `crates/openengine-cluster-server/` | Server-side transport and request handling for target services. |
| `crates/openengine-cluster-testkit/` | Protocol generation, fixtures, and compatibility/conformance test support. |
| `ui/` | React/TypeScript browser workspace for profile editing and run history. The Rust host performs validation, transforms, and persistence. |
| `sdks/python/` | Typed asynchronous Python client. Platform-specific distributions include the matching native executable. |
| `world/` | Separate Rust/web workspace for repository and software-factory history visualization and replay. |
| `npm/lastshot/` | npm installer/launcher, bundled native executable handling, and agent-skill installation. |
| `plugins/` | Integrations and skills for supported agent clients, with shared metadata and packaging logic. |
| `docker/lastshot-target/`, `charts/lastshot-target/` | Self-hosted target image and Kubernetes Helm chart. |
| `protocol/` | Generated protocol artifacts, fixtures, and API contract references. |
| `docs/`, `tests/`, `scripts/` | User/developer docs, repository tooling, generated docs, distribution checks, and integration tests. |

### Main Rust subsystems

The Rust product crate is divided into modules rather than a single engine file. Major module families include:

- **Admission and contracts:** graph/profile expansion, runtime validation, input checks, and frozen admitted definitions.
- **Reducer and execution:** state reduction, scripts, process/session orchestration, node execution, worker catalog, and lifecycle supervision.
- **Harness adapters:** core and contributed adapters translating Lastshot node requests to agent-specific CLIs and native protocols.
- **Local, target, and Platform controllers:** launch paths for local execution, direct target service, and hosted/managed orchestration.
- **Run ledger and observability:** SQLite-backed event history, status projection, logs/watch/attach, run history, token usage, failure evidence, and replay.
- **Checkpoints and workspaces:** snapshots, managed/local workspace policies, file seeds and publications, recovery, cleanup, and ownership checks.
- **Delivery and review:** source/issue adapters, forge APIs, PR feedback, issue/comment delivery, branch/worktree handling, and delivery receipts.
- **Runtime configuration and credentials:** runtime-plan resolution, named connection requirements, private credential resolution, and environment scoping.
- **Workspace UI API:** profile bootstrap, authoring, validation, conditional saves, and history projection for the browser.
- **Active Memory and wait/request handling:** lessons across runs, human input, scheduled pauses, and related lifecycle state.

### Protocol and transport

The Rust protocol crate owns the wire contract. The client and server crates own framing and network transport; they should not independently redefine payload semantics. The protocol is generated from Rust DTOs and checked against retained fixtures. The API supports local clients and direct/hosted targets, including durable submission, lifecycle control, observation, file operations, and target capabilities.

The product distinguishes public run identity and retained history from private storage selectors. It uses cursors for observation boundaries, explicit versions/capabilities for compatibility, typed file references, and strict input/output validation. Compatibility fixtures are used to detect changes that would break released readers.

## 4. Graph and runtime model

### Graph elements

The graph is a typed program describing executable steps, relationships, shared state, outcomes, and bounds. Major structural nodes include:

- `step` and `verifier` for work or evaluation.
- `seq` for ordered children.
- `par` for concurrent branches, with join policies such as all, any, quorum, or first.
- `map` for bounded fan-out across a list.
- `choice` for selecting declared routes based on structured signals.
- `loop` for bounded repetition.
- `succeed` and `fail` for terminal outcomes.
- Request/approval, wait, issue, comment, delivery, file, and script operations as supported by a graph and runtime.
- Profile imports to compose saved subgraphs.
- Peer networks for communication between agents within a stage.

Routes and conditions are structured data, not prompt-supplied executable code. Every route and retry limit must be declared and admitted by the engine.

### Runtime plans

Each agent node is bound to:

1. a harness/agent CLI,
2. a provider,
3. a provider-owned model identifier,
4. optional named connections containing required environment field names,
5. optional node-specific settings such as lane, effort, session behavior, or machine size.

A default runtime lane can apply to all nodes, while bindings override the lane for individual nodes. A graph may, for example, use Codex for implementation and Claude Code for review. Model identifiers remain opaque to Lastshot; compatibility is checked at the harness/provider level, not by verifying the model exists or supports every requested feature.

Graphs and runtime plans are separate so a saved process can be run on different local or remote targets and configured with different agent/provider choices.

### Deterministic vs model-driven decisions

The engine deterministically enforces admission, graph order, data validation, routing rules, concurrency bounds, and iteration limits. Agent judgement still determines the content of agent outputs and reviewer verdicts. User-authored scripts provide an additional deterministic option; scripts are local-only in the documented runtime contract. External CI remains authoritative and cannot be bypassed by a graph verdict.

## 5. Agent and provider integrations

Official local builds document these harnesses:

| Harness | Documented providers | Distribution |
| --- | --- | --- |
| Codex | OpenAI, OpenRouter, gateway, Bedrock, Foundry | Core |
| Claude Code | Anthropic, OpenRouter, gateway, Bedrock, Foundry | Core |
| GitHub Copilot CLI | GitHub, OpenAI, Anthropic, OpenRouter, gateway, Bedrock | Core |
| Pi | Anthropic, OpenAI, OpenRouter, gateway, Bedrock, GitHub, Google | Core |
| Antigravity | Google | Core |
| OpenCode | OpenAI, Anthropic, OpenRouter, Bedrock, gateway, GitHub, OpenCode, OpenCode Go | Contributed |
| Hermes | OpenAI, Anthropic, OpenRouter, gateway, GitHub, Bedrock | Contributed |

Adapter-specific CLI versions, native protocols, authentication behavior, and permissions are owned by each adapter. Local execution uses installed agent CLIs and their logins where supported. Contained runs use explicitly declared connection fields and private runtime state. A target enables a harness only if its registry/capability advertisement includes it.

Credentials are referenced by connection name and environment field, not embedded in graph/runtime documents. The documented design keeps secret values out of the graph, runtime JSON, run ledger, and observation records. Provider-specific authentication details remain adapter-owned.

## 6. Targets and execution placement

| Target | Execution and state | Typical use |
| --- | --- | --- |
| Local | Runs as the caller in a selected folder; run history is local. | Development, local-only edits, review, and scripting. |
| Direct/self-hosted | A persistent service in infrastructure controlled by the user; checkout and ledger live on the target. | Docker, Kubernetes, or a separately managed target machine. |
| Hosted | A managed target service with its own account, organization, policy, queue, and credential management. | Managed team or organization runs. |

The target and model provider are separate. A self-hosted target does not mean model inference happens locally: the configured agent sends the code and context needed by its model provider.

### Workspaces

- Repository mode is the default for Git-oriented work and delivery.
- Local workspace mode can use a folder without Git when delivery is not required.
- Local in-place runs edit the selected folder; their checkpoint behavior differs from managed copies.
- Managed workspaces can be seeded from typed stored files and can be retained when suspended/failed for recovery.
- A disposable managed copy can freeze the current folder's files and executable bits.
- Named targets generally use managed placement and require target capability support.
- File inputs, answers, and publications are copied or referenced according to typed ownership/lifetime rules; ordinary string paths do not automatically publish files.

### Targets and safety constraints

The public Docker image is documented for Linux amd64. The Helm chart targets a single direct target on Linux amd64 with a persistent POSIX-compatible volume. The direct target API is unauthenticated in the documented default configuration: keep it on loopback or a trusted private network, or put it behind an authenticated reverse proxy. Kubernetes service reachability must also be restricted to trusted workloads.

## 7. Delivery, source systems, and automation

### Git and forge delivery

Delivery nodes support GitHub, GitHub Enterprise, GitLab, Azure Repos/Azure DevOps, and Forgejo, subject to server/version and credential requirements. The system can push branches, open or update PRs/MRs, read CI and review status, process eligible feedback, wait for required checks, and merge when explicitly configured and permitted.

Delivery can run locally or on a target. Local delivery can use native forge CLI authentication or declared connection values. Target delivery uses declared target-side source and forge connections. Source credentials and model-provider credentials are separate concerns.

The built-in software-change workflow supports local-only output, push-only, PR delivery, and merge-oriented delivery modes. PR/merge policy and required checks remain under the forge's authority; a graph-level approval does not override repository branch protection.

### Issue and project tracking

Runs can start from supported GitHub, Jira, or Linear issues, and delivery integrations include issue/comment operations for supported systems. Azure Boards is also represented in issue workflows. Source adapters isolate host-specific reads and writes behind common interfaces.

### File workflows

Graphs can consume files, publish attachments for a human request, accept file-path answers, edit files, and publish final artifacts. Typed references bind files to an owner/scope and immutable publication address. Local paths are live references and can change or disappear. Managed publications can remain downloadable after a temporary workspace is gone, until cleanup removes them.

## 8. Persistence, recovery, and observability

Local run history uses SQLite ledgers. A run stores an event sequence and can be inspected without claiming recovery/control ownership. Watch/log consumers reconnect with cursors; the browser can replay a retained history. Older histories are handled by storage readers and explicit compatibility rules.

Recovery is designed around the original run identity and selected retained history. It can resume suspended/failed runs, restore an eligible checkpoint, or restart while preserving the current workspace unless the caller explicitly requests discard. Checkpoint restore is constrained by the admitted graph, workspace policy, source revision, and selected entry. A lost controller is distinguished from unavailable/unknown evidence; inspection should not silently rewrite history or claim a run has failed.

Run status separates graph outcome from final controller/runtime settlement and delivery receipts. This avoids treating a successful graph as proof that finalization or delivery succeeded. Token totals and diagnostics preserve unknown/incomplete information rather than silently treating missing data as zero.

The browser UI exposes two complementary views:

- **Steps**: chronological executions and attempts.
- **Graph**: the admitted workflow and its state at the selected replay position.

Both use the same history and replay position. Active runs can stream new history; finished runs remain inspectable.

## 9. Browser workspace UI

The workspace UI is a React/TypeScript/Vite application. React Flow and ELK render and lay out graphs. Its key functions are:

- Edit graph profiles and runtime bindings.
- Validate and transform draft documents through the Rust workspace API.
- Preserve custom connections and saved selections, including choices unavailable on the current host.
- Save with workspace identity and revision checks to avoid overwriting concurrent edits.
- List profiles and runs, follow active history, inspect node details, and replay completed runs.
- Embed into a host application through a versioned `postMessage` bridge.
- Respect host-advertised capabilities for file inspection, downloads, and request attachments.

The UI itself is not the workflow engine: Rust owns graph validation, outcome/data transformations, host routes, and history replay. The built frontend is embedded by the Rust `ui` feature. The standalone UI listens on loopback by default; it is intended for a trusted single-user host.

## 10. Python SDK and programmatic use

The Python SDK is an async typed client for local, direct, and named hosted targets. It ships the matching native executable for supported OS/CPU wheels. Its API offers:

- `Client` configuration and typed runtime/preset objects.
- Synchronous-to-completion `run()` and durable-handle `submit()`.
- Run status, event watch, logs, answer, steering, resume, checkpoint and file operations.
- Graph/runtime submission using exact typed protocol documents.
- Local worktree options and hosted stack submission.
- Typed exceptions carrying still-active run handles or structured error information.

The import module and package are named `lastshot`; the distribution is `the-open-engine-lastshot`. The SDK delegates authoritative graph/runtime work to the packaged native CLI rather than implementing a second engine.

## 11. Plugins, skills, and Agent Client Protocol

The npm installer can install Lastshot agent skills for supported client environments, including Claude Code, Codex, GitHub Copilot, Pi, and Antigravity. Skills explain how to invoke workflows, plan changes, design graphs, or initialize memory. Plugin packages expose Lastshot in supported agent applications without requiring users to interact with the CLI directly.

An experimental ACP path can expose a saved Lastshot graph as an Agent Client Protocol agent. This uses the same graph/runtime/admission concepts while integrating with ACP clients.

## 12. World visualization

`world/` is a distinct Cargo workspace with its own core, CLI, web player, lockfile, tests, and versioning. The feature visualizes Git history as a map of repositories, directories, and files, and can replay activity. It can also visualize factory feeds from hosted platforms or custom adapters.

World has explicit privacy controls: broad external repository discovery and coding-agent transcript scanning are opt-in. Public snapshot export removes local paths and sensitive operational detail. Factory feeds have typed identities and preserve source scopes; ambiguous references do not create speculative graph edges. The main Lastshot CLI links the World launcher only when built with the `world` feature; native releases may include its player.

## 13. Repository layout and useful entry points

| Path | Start here for |
| --- | --- |
| `README.md` | Product summary, workflows, graph features, installation, and main integration paths. |
| `lastshot/src/main.rs`, `lastshot/src/lib.rs` | CLI entry and Rust product library. |
| `lastshot/src/native_v2_cli.rs` and adjacent CLI modules | Native command definitions and wiring. |
| `lastshot/src/native_v2_admission/` | Graph/profile admission and validation. |
| `lastshot/src/full_v1_reducer.rs` | Graph execution/state reduction. |
| `lastshot/src/execution/` | Process execution and cleanup. |
| `lastshot/src/harnesses/` | Core and contributed agent adapters. |
| `lastshot/src/v2_run_ledger/`, `lastshot/src/native_v2_observability/` | Durable history and run observation. |
| `lastshot/src/native_v2_checkpoints/`, `lastshot/src/native_v2_files/` | Recovery, checkpoints, and file workflow contracts. |
| `lastshot/src/native_v2_delivery/`, `lastshot/src/source_code/` | Delivery, forge, and source integrations. |
| `crates/openengine-cluster-protocol/` | Public protocol types and validation contracts. |
| `crates/openengine-cluster-client/`, `crates/openengine-cluster-server/` | Protocol client and server transports. |
| `ui/src/` | Browser editor, graph projection, and run reader. |
| `sdks/python/src/lastshot/` | Python SDK implementation. |
| `world/core/`, `world/cli/`, `world/web/` | Map/replay subsystem. |
| `npm/lastshot/` | npm wrapper, installation, and skills. |
| `plugins/` | Agent integration packages and canonical skills. |
| `docker/lastshot-target/`, `charts/lastshot-target/` | Self-hosted deployment artifacts. |
| `protocol/openengine-cluster/` | Generated wire fixtures and protocol artifacts. |
| `docs/` | Product, developer, CLI, protocol, and operations documentation. |
| `tests/`, `lastshot/tests/`, `sdks/python/tests/`, `world/**/tests/` | Rust, Python, UI, tooling, protocol, and integration tests. |
| `scripts/`, `.github/workflows/` | Packaging, generation, release, CI, docs, and repository automation. |

## 14. Technology and packaging

- **Rust 2024 edition** for the CLI/engine and protocol client/server crates.
- **Tokio** for async task/process/network operations.
- **Serde/JSON Schema tooling** for typed JSON boundaries and graph/runtime validation.
- **SQLite** for local durable state and history.
- **React, TypeScript, Vite, React Flow, ELK** for the browser UI.
- **Python 3.11+** for the SDK.
- **Node.js** for npm packaging, UI and repository tooling.
- **Docker and Helm** for self-hosted targets.
- **MIT** licensing, subject to checking each component's included license files.

Published channels documented by the project include npm for the CLI, PyPI for the Python SDK, GitHub release archives, a container registry image, and an OCI Helm chart. Product versions and generated assets are coordinated by repository release tooling.

## 15. Build, run, and validate

### Run the workspace UI from this source checkout

The UI has already been built and the Rust UI server was started in this working session. It responded successfully at:

**http://127.0.0.1:4173/ui/**

To reproduce from the repository root with Node.js meeting the UI manifest's version requirement and the pinned Rust toolchain installed:

```sh
npm --prefix ui ci --ignore-scripts
npm --prefix ui run build
cargo run -p lastshot --features ui -- ui
```

The standalone development server uses loopback. Keep it on a trusted local machine.

### Install and run the CLI

```sh
npm install --global @the-open-engine-company/lastshot
lastshot --help
```

Install and authenticate the agent CLI(s) selected in your runtime. For a first local-only workflow, use the built-in software-change graph with delivery disabled. Delivery is not just a prompt setting: PRs require the right Git repository, branch state, forge login or connection, and applicable permissions.

### Project checks

The repository documents checks by area:

```sh
npm run check                 # JS lint, tooling tests, distribution and protocol checks
npm run rust:check            # Rust fmt, clippy, tests and docs
npm --prefix ui test
npm --prefix ui run build
python -m mkdocs build --strict
```

The Rust workspace check in this environment completed successfully after the rename. JavaScript lint also passed. Python source/test bytecode compilation passed. The full Node tooling test suite did not pass in this environment: some tests require a Git checkout, GitHub CLI (`gh`), and external release/test fixtures. The provided workspace snapshot has no `.git` directory, which prevents Git-dependent tests from validating the checkout. These failures are environment/fixture constraints observed here; they do not establish that the complete suite passes.

## 16. Security, privacy, and operational considerations

### Documented protections

- Local runs are documented as requiring no Lastshot account and sending no Lastshot telemetry.
- Model-provider processing remains separate: the provider receives code/context used by its agent.
- Connection secrets are kept separate from graph/runtime documents and the run ledger.
- Protocol and file operations use typed references, explicit scopes, capability checks, and authorization boundaries.
- Local inspection is intended to be read-only and not to claim controller ownership.
- Recovery preserves the current workspace by default; discarding current changes requires explicit choice.
- Security reports should be sent privately rather than filed as public issues, following `SECURITY.md`.

### Important user-facing cautions

- **Model data handling:** local/self-hosted execution does not imply local model inference. Review provider data policies before using private code.
- **Direct target exposure:** the documented direct target has no built-in authentication. Bind to loopback/private trusted networking or provide an authenticated reverse proxy and restrict WebSocket access.
- **Shared workspaces:** parallel agents and reviewers may share a checkout. A reviewer's instruction not to edit does not enforce filesystem isolation.
- **Local permissions:** local agents execute with user-level access and native CLI configuration. Review harness permissions, scripts, MCP servers, plugins, and runtime setup hooks.
- **Forge delivery:** delivery can publish existing branch commits; inspect branch/worktree/base selection before enabling push, PR, or merge.
- **Secrets:** avoid passing credentials through task text, graph fields, or ordinary environment values when the named connection facility is available.
- **Run cleanup:** detached or suspended work can continue after the terminal closes. Use explicit status, resume, suspend, or force-stop operations as appropriate.
- **Self-hosting:** Docker/Helm requirements and target capabilities are distinct from local execution; the documented images and chart have platform and privilege assumptions.

## 17. Rebranding status and release caveats

This checkout was changed from the former Zeroshot naming to Lastshot across package names, source identifiers, user documentation, directories, skills, plugin names, and product assets. Current source-side identities include:

- Rust package/binary: `lastshot`
- Python distribution/import package: `the-open-engine-lastshot` / `lastshot`
- npm package/command: `@the-open-engine-company/lastshot` / `lastshot`
- Container/chart naming: `lastshot-target`
- Product URLs in the edited documentation: `lastshot.sh` and `the-open-engine/lastshot`

The local rename does not establish that the domain, npm name, PyPI name, GitHub repository, container namespace, chart, plugin marketplace IDs, or service endpoints have been registered or redirected. Verify ownership and publication destinations before publishing or directing users to them. Existing users also need a migration/compatibility plan for old command names, installed packages, environment variables, config/state directories, target registrations, URLs, and stored profiles. The installation process and old release channels should not be assumed to provide that migration automatically.

## 18. Project status summary

Lastshot is a substantial Rust-first agent workflow product with:

- A graph-based deterministic orchestration core.
- Multiple agent harnesses and provider lanes.
- Durable local and target-hosted run lifecycles.
- Code review, repair, testing, issue, file, and forge-delivery workflows.
- A browser workspace, Python SDK, plugins/skills, direct target deployment, and World visualization.
- Versioned typed protocols and conformance-oriented tests.

It is best understood as an **orchestration/control plane for coding agents**, rather than a model, IDE, or replacement for CI. It controls what agents may do next and records evidence, while model providers perform inference, external CI/forge services retain their own authority, and users remain responsible for credentials, policy, and delivery configuration.

## Sources and further reading

- [README.md](README.md)
- [Documentation index](docs/index.md)
- [Graph concepts](docs/concepts/graphs.md) and [execution concepts](docs/concepts/execution.md)
- [Runtime plans and credentials](docs/concepts/runtimes-and-connections.md)
- [Targets](docs/concepts/targets.md)
- [Harness adapter catalog](docs/project/harness-adapters.md)
- [Run observation and recovery](docs/guides/observe-and-control.md)
- [Forge delivery](docs/guides/forge-delivery.md)
- [File workflows](docs/guides/file-workflows.md)
- [Workspace UI guide](ui/README.md)
- [Python SDK guide](docs/guides/python-sdk.md)
- [World replay guide](world/README.md)
- [Contribution and validation guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
