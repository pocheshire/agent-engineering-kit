# Agent Engineering Kit (AEK)

AEK is a **spec-driven development (SDD) framework for coding agents**.
Start with one request in plain language. Your agent inspects the project,
checks who relies on the current behavior and follows the project's rules.
Each repository pins its own AEK version and chooses when to upgrade.

[![AEK checks](https://github.com/pocheshire/agent-engineering-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/pocheshire/agent-engineering-kit/actions/workflows/ci.yml)

**AEK 2.0.0** · [Release and checksums](https://github.com/pocheshire/agent-engineering-kit/releases/tag/v2.0.0) · [Changelog](CHANGELOG.md) · [Privacy policy](PRIVACY.md) · [MIT license](LICENSE)

[Quick start](#quick-start-with-codex) · [Workflow](#how-work-moves-through-aek) · [Release installation](#release-installation) · [Project setup and maintenance](#what-happens-in-your-project)

## Quick start with Codex

Use a reviewed `v2.0.0` checkout or extract the release ZIP.
Use the ZIP and matching `SHA256SUMS` from the same package build.
Extract into a new directory and stop if any step fails.

```sh
shasum -a 256 -c SHA256SUMS &&
unzip agent-engineering-kit-2.0.0.zip -d ./aek-release &&
cd ./aek-release/agent-engineering-kit
```

From the release root, use Python 3.9 or later to verify the kit and inspect
the projects you intend to use. This example examines two neighboring project
directories. Use the actual paths you have chosen.

```sh
python3 -IB scripts/validate.py &&
python3 -IB skills/agent-engineering-kit/core/aek.py overview ../example-a ../example-b
```

Review each result. An absent installation is a valid observation. For an
existing pin, use [upgrade preview](docs/installation.md#overview-and-upgrade-preview)
and the [major-version migration guidance](docs/compatibility.md) before applying
an update.

In the Codex profile where you want to use AEK, register this local
directory and verify that the plugin is installed and enabled. If the profile
already uses this marketplace name, review its current source before switching.
The [platform guide](docs/platforms.md#codex-repository-plugin) covers marketplace
inspection and replacement.

```sh
codex plugin marketplace add "$PWD" &&
codex plugin add agent-engineering-kit@agent-engineering-kit &&
codex plugin list --json --marketplace agent-engineering-kit
```

Open `example-a` as the primary folder in Codex and start a chat. Ask “Connect AEK
to this project and preserve its existing rules.” Review and approve the proposed
changes, then check the selected pin and its static integrity with
`python3 -IB skills/agent-engineering-kit/core/aek.py audit ../example-a`
from the release directory.

### Verify the connection

Open the connected project as the primary folder in a fresh Codex chat and ask
“Read this project's README, tell me its first setup step, and make no edits.”
Look for reads through `.aek/ENTRY.md` and the pinned authority rules before
the session reads product files. The
plugin list shows host installation, the audit checks the project pin, and the
fresh task shows which instructions the session used. A vendored pin travels
with the repository. A linked pin needs access to its recorded relative source.

[Overview and preview](docs/installation.md#overview-and-upgrade-preview) ·
[Compatibility and migration](docs/compatibility.md) ·
[Candidate build and verification](docs/releasing.md#local-candidate) ·
[Comparative evaluation](docs/program-evaluation.md)

## How work moves through AEK

This example uses AEK 2.0.0. Each project follows its installed workflow
until you [upgrade its pin](docs/compatibility.md#upgrading-to-200).
Updating the plugin alone leaves existing projects on their previous version.

Suppose you ask for a tab-separated order export. The agent checks the
command and finds a scheduled job that relies on the current CSV output.
It shows you what would happen if the last order lacked a quantity. Should
the export skip that order or reject the batch before writing even a header?

**You confirm the scenario before the first draft**, even if your request
already covered every case. The agent reuses your decisions. If you ask for
implementation, you then approve the specification and its plan separately.

[![After discovery, the agent interviews you before drafting, then seeks separate approvals for the specification and plan. Only explicit consent permits a shorter route for a local correction. Both routes end with verified results and open checks.](docs/aek-workflow.svg)](docs/aek-workflow.svg)

Ask in plain language or choose a skill. Both use the project's
[decision rules](skills/agent-engineering-kit/core/CONTRACT.md#workflow-for-changes).

| Your request | Codex skill | What to expect |
| --- | --- | --- |
| “Prepare a specification for tab-separated orders.” | `aek-spec` | After the interview, a [ready specification](docs/workflows.md#when-a-specification-is-ready) with observable checks. Work stops at the document. |
| “Implement the new export format.” | `aek-feature` | The agent plans against the approved specification. After you approve the plan, it implements and checks each stage. |
| “Correct this typo in the help text.” | `aek-small-change` | The agent checks the wording and its uses, then waits for your consent to make just that edit without a separate interview, specification and plan. |
| “The exporter drops the last row. Fix it.” | `aek-bugfix` | The agent traces the failure. A reproduced, isolated bug can take the same short route with your explicit consent. Wider impact calls for the full workflow. |

In the [worked interview](skills/agent-engineering-kit/core/DOCUMENTATION.md#worked-interview)
the owner adds two recipients. Either the [specification](skills/agent-engineering-kit/core/SPEC_EXAMPLE.md)
or the [plan](skills/agent-engineering-kit/core/WORKFLOW.md#worked-plan)
gives you the inputs, expected bytes and checks at both destinations.
The plan also shows which work can proceed while one test environment is offline.
See the [template](skills/agent-engineering-kit/core/SPEC_TEMPLATE.md) and
[workflow guide](docs/workflows.md#select-a-workflow).

## AEK and GitHub Spec Kit

| Team question | AEK 0.5.1 | GitHub Spec Kit 1.4.5 (stock Full SDD Cycle) |
| --- | --- | --- |
| What did the owner approve? | The owner approves a specific specification and then a plan bound to it. The offline check detects edits to either file before implementation. | The workflow pauses for separate specification and plan decisions, stores its place and resumes by run ID. Rejection ends the run. |
| How do we know the feature works for its consumers? | The agent traces each promised outcome to an observable check for that consumer. | The plan, tasks and tests connect requirements to user scenarios. |
| Who checked the delivered code? | A reviewer independent of the authors checked the final files in both trials. The reviewed files matched the locally accepted patch. | In both stock runs the author checked the final diff. A separate agent contributed during planning. |
| What decision did the handoff support? | Both handoff documents explicitly addressed local acceptance and advised holding release. The iOS chat reply made only the release decision explicit. | Both authors reported their tests and outstanding checks. The team still had to decide whether to accept locally and whether to release. |
| How long did local acceptance take? | CLI **18m 31s**, three owner-representative contacts. iOS **19m 35s**, five contacts. | CLI **15m 25s**, three contacts. iOS **38m 24s**, four contacts. |

Both tools passed the same 17 CLI checks and 26 iOS checks. Each pair used
the same starting code, model and acceptance criteria. The AEK workflow was
tested during final release qualification. The times include model
capacity waits on the AEK CLI run and operator recovery on the Spec Kit iOS
run. They describe these two features. [Trial conditions and release verification](docs/validation.md#051-release)
· [GitHub's stock workflow](https://github.com/github/spec-kit/blob/v1.4.5/workflows/speckit/workflow.yml)

## Release installation

Use the repository plugin for the setup skill and all four named workflow
skills. The standalone global skill provides the setup entry. Both use the
same engineering core. AEK's local tools require Python 3.9 or later.

### Repository plugin

To install the 2.0.0 plugin in Codex CLI, run

```sh
codex plugin marketplace add pocheshire/agent-engineering-kit --ref v2.0.0 &&
codex plugin add agent-engineering-kit@agent-engineering-kit &&
codex plugin list --json --marketplace agent-engineering-kit
```

Next, open the repository you want to connect as the primary project in Codex.
Start a new chat and ask “Connect AEK to this repository and preserve its
existing engineering rules.” The agent inspects the repository and proposes a
setup for approval. For a read-only assessment, ask “Audit this project's
readiness for AEK.” If you already use an older marketplace tag, follow the
[tag-switch procedure](docs/platforms.md#codex-repository-plugin).

### Global skill

For a first installation, use a reviewed release checkout.

```sh
git clone --branch v2.0.0 --depth 1 https://github.com/pocheshire/agent-engineering-kit.git &&
cd agent-engineering-kit &&
python3 -IB scripts/install_skill.py
```

The installer uses `~/.agents/skills/agent-engineering-kit`. For an existing
1.x installation, [review the migration](docs/compatibility.md#upgrading-to-200)
and use `python3 -IB scripts/install_skill.py --allow-major` after approval.
Conflicting local changes stop the operation. Remove the skill with
`python3 -B scripts/install_skill.py --uninstall` from the reviewed checkout.

After installing the skill, open the target project in a new chat and ask it to
connect AEK. You can select `$agent-engineering-kit` or ask in your own language,
for example «Подключи AEK к текущему проекту».

## Portable use

Download the matching ZIP and SHA256SUMS from
[published releases](https://github.com/pocheshire/agent-engineering-kit/releases),
or use a reviewed tagged checkout. Give the directory to your agent and say:

> Read START_HERE.md. Help prepare /path/to/my-project for autonomous development.

After opening [START_HERE.md](START_HERE.md), the agent discovers the target and
intent. If only the KIT was supplied, it asks one short question about the missing
target or whether to audit or adapt. Clear intent needs no repeat question.

## What happens in your project

The setup skill chooses an operation from your request.

| Operation | Result |
| --- | --- |
| Initialize | Discover requirements, propose architecture and prepare the engineering environment |
| Adopt | Map existing project rules to AEK, apply the approved setup and verify the adapted workflow |
| Audit | Review readiness or installed conformance without making changes |
| Upgrade | Compare old baselines and incoming files, revisit affected rules and verify the adapted workflow |
| Recovery | Restore the trusted, exact installed pin within the authorized scope |

On adoption, the installer appends a pointer to `AGENTS.md` and records
project settings in `.aek/`. Commit the managed instructions and the default
vendored runtime to give other contributors the same workflow on checkout. An audit can
also assess an existing project's readiness before you connect it.

| Integration | Dependency arrangement |
| --- | --- |
| Vendored — default | The project stores its pinned runtime and loads it directly during development |
| Linked | The project uses a pinned, reachable relative source, which may be outside the project |

Repeated installation is safe. Vendored upgrades carry forward
non-overlapping local edits and report conflicts for review. Linked upgrades
check that the new source preserves local edits in the old source. Recovery
uses the exact recorded version. [Installation and recovery guide](docs/installation.md)

## Updating AEK

1. [Review what changes](docs/compatibility.md#upgrading-to-200). If a linked
   project uses a core inside the skill or plugin you are about to replace,
   [move that dependency first](docs/compatibility.md#protect-linked-projects).
2. Update each Codex entry you use. [Switch the plugin tag](docs/platforms.md#codex-repository-plugin)
   or [upgrade the standalone skill](docs/platforms.md#codex-global-skill).
   Start a fresh session and check which entry it opens.
3. Ask for a [preview](docs/installation.md#overview-and-upgrade-preview)
   in each project. For a linked installation, select the new relative source.
   Check the proposed changes to `AGENTS.md`, `.aek/ENTRY.md` and the pin.
4. Reconcile local instructions with the new workflow. After approval, apply
   the reviewed preview. Audit the result and try a task that uses the changed rule.

## Sustained development and evaluation

Agents use [Discovery Loops](docs/workflows.md#discovery-loops) by default
for substantial tasks, alone or with subagents. For smaller tasks, ask for
the loop explicitly. Existing projects keep their pinned rules until you
[upgrade them](#updating-aek).

<details>
<summary>How a Discovery Loop works</summary>

[![Collect data, analyze the gap, form and test a hypothesis, implement if allowed, then evaluate the result.](docs/discovery-loops.svg)](docs/discovery-loops.svg)

If the test refutes the hypothesis, skip the change and investigate another
cause. If a gap remains after a change, use it to choose the next check.
Each loop stays within the agreed scope and budget.

</details>

AEK's [workflow](docs/workflows.md) guides agents through bounded repair loops,
current-revision checks, durable checkpoints and actual reviewer results. It
calls for explicit model/effort choices when the host supports them, narrower
briefs for delegated work and scripts for mechanical checks. Native Goals are
optional and require an explicit user request. Modernization starts with one
pilot, shared-input parity checks and a verified rollback path.

The offline `aek.py work` helper validates task, attempt, delegation and
modernization records and evaluates repeated-run evidence. Repository tools
prepare staged evaluator views, render Codex permission profiles and capture
observed model/effort/usage. These tools do not start workers, execute project
checks or authenticate claims. AEK adds no background orchestrator, hooks,
telemetry or runtime network dependency.

## Platforms and verified results

| Entry | Status |
| --- | --- |
| Portable KIT | Offline release checks cover installation, upgrade, conflict handling and recovery. |
| Codex repository plugin | Codex CLI and the server bundled with ChatGPT Desktop installed 0.6.0 and loaded each of the five skills on explicit selection. The checks used a local test endpoint. [Validation details](docs/validation.md#060-release-candidate) |
| Codex global skill | The standalone setup skill has installation, update and recovery checks and historical Desktop setup trials. |
| Claude Code | Adapter available. Runtime verification is pending. |
| Cursor and other clients | Runtime compatibility is unverified. |

GitHub hosts the release and repository marketplace. Official directory listing
has a separate submission and review process. [Validation reports](docs/validation.md)
· [Platforms and installation](docs/platforms.md)

## Documentation and contributing

- [Agent entry](START_HERE.md) and [canonical engineering contract](skills/agent-engineering-kit/core/CONTRACT.md)
- [Installation and recovery](docs/installation.md), [platforms](docs/platforms.md), [compatibility](docs/compatibility.md)
- [Development workflows](docs/workflows.md) and [workflow record format](docs/workflow-format.md)
- [Comparative evaluation](docs/program-evaluation.md), [evaluator isolation](docs/evaluation-isolation.md), [Codex permissions](docs/codex-permissions.md), [rollout observation](docs/codex-observation.md)
- [Contributing](CONTRIBUTING.md), [adapter development](docs/adapters.md), [security](SECURITY.md), [provenance](docs/provenance.md)

Licensed under [MIT](LICENSE).
