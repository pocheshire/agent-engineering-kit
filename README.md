# Agent Engineering Kit (AEK)

AEK is a **spec-driven development (SDD) framework for coding agents**.
Start with one request in plain language. Your agent inspects the project,
asks about unresolved product choices and runs the workflow for you.
Each repository pins its own AEK version and chooses when to upgrade.

[![AEK checks](https://github.com/pocheshire/agent-engineering-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/pocheshire/agent-engineering-kit/actions/workflows/ci.yml)

**Version 0.6.0** · [Published releases](https://github.com/pocheshire/agent-engineering-kit/releases) · [Changelog](CHANGELOG.md) · [Privacy policy](PRIVACY.md) · [MIT license](LICENSE)

[Workflow](#how-work-moves-through-aek) · [Quick start](#quick-start-with-codex) · [Project setup and maintenance](#what-happens-in-your-project)

## How work moves through AEK

For a substantial feature, the agent drafts a specification that defines
**what to build**. Once you approve it, the agent proposes a plan for
**how to build it**. Coding starts after you approve the plan.

[![You describe a feature. Your agent uses AEK to draft the specification, plan the work, coordinate subagents and verify the integrated feature against the specification. You get the feature, test and review results, and a recommendation on whether to accept it.](docs/aek-workflow.svg)](docs/aek-workflow.svg)

Suppose you want to export orders as tab-separated values (TSV). The agent
inspects the existing exporter and asks how to handle missing quantities if
the project leaves that choice open. It checks that the new format uses tabs
and that existing scripts still get the same CSV output by default. It reports
what passed, what failed and what remains open.

The agent chooses a workflow based on your request. You can also name a
skill directly. A small edit can go straight to a focused change and check.

| Your request | Codex skill | What comes back |
| --- | --- | --- |
| “Read the export command and prepare a specification for tab-separated output.” | `aek-spec` | A versioned specification with scope, observable requirements, acceptance checks and decisions for approval. A supplied draft goes through the same template with proposed changes shown to the owner. |
| “Implement the new export format.” | `aek-feature` | For substantial work, a specification for approval, then a plan for separate approval. Implementation follows plan approval. The lead integrates the work and reports check results. |
| “Rename this command in the help text.” | `aek-small-change` | A focused edit and a check of the affected help output. |
| “The exporter drops the last row. Fix it.” | `aek-bugfix` | A reproducer that shows the missing row, a fix and the result of rerunning the same check. |

If you ask only for a specification, the agent stops there. If you later
request implementation, it reuses the approved specification and proposes
a plan for your approval. Substantial plans normally get an independent
review first. After approval, the lead agent delegates independent work when
the host and project permit it, integrates the changes and verifies the
result against the specification for each affected consumer.

[Worked export specification](skills/agent-engineering-kit/core/SPEC_EXAMPLE.md) ·
[Specification template](skills/agent-engineering-kit/core/SPEC_TEMPLATE.md) ·
[Workflow and delegation](docs/workflows.md#select-a-workflow)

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

## Quick start with Codex

Use the repository plugin for the setup skill and all four named workflow
skills. The standalone global skill provides the setup entry. Both use the
same engineering core. AEK's local tools require Python 3.9 or later.

### Repository plugin

To install this version in Codex CLI once its tag is available, run

```sh
codex plugin marketplace add pocheshire/agent-engineering-kit --ref v0.6.0
codex plugin add agent-engineering-kit@agent-engineering-kit
codex plugin list --json
```

Next, open the repository you want to connect as the primary project in Codex.
Start a new chat and ask “Connect AEK to this repository and preserve its
existing engineering rules.” The agent inspects the repository and proposes a
setup for approval. For a read-only assessment, ask “Audit this project's
readiness for AEK.” If you already use an older marketplace tag, follow the
[tag-switch procedure](docs/platforms.md#codex-repository-plugin).

### Global skill

Once the tag is available, install the self-contained skill from the reviewed
release checkout.

```sh
git clone --branch v0.6.0 --depth 1 https://github.com/pocheshire/agent-engineering-kit.git
cd agent-engineering-kit
python3 -B scripts/install_skill.py
```

The installer uses `~/.agents/skills/agent-engineering-kit`. You can rerun it safely.
Conflicting local changes stop the operation. Remove it with
`python3 -B scripts/install_skill.py --uninstall` from the reviewed checkout.

After installation, open the target project in a new chat and make the same
setup request. You can select `$agent-engineering-kit` explicitly or ask in
your own language, for example «Подключи AEK к текущему проекту». In subsequent
chats, open the project as the primary folder so Codex can read its
`AGENTS.md` instructions.

## Portable use

Download the matching ZIP and SHA256SUMS from
[published releases](https://github.com/pocheshire/agent-engineering-kit/releases),
or use a reviewed tagged checkout. Give the directory to your agent and say:

> Read START_HERE.md. Help prepare /path/to/my-project for autonomous development.

After opening [START_HERE.md](START_HERE.md), the agent discovers the target and
intent. If only the KIT was supplied, it asks one short question about the missing
target or whether to audit or adapt. Clear intent needs no repeat question.
Attaching an archive alone does not guarantee activation on every platform.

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

1. Update the Codex entry. For the repository plugin, switch the
   marketplace to the new tag and reinstall the plugin. For the standalone
   skill, rerun its installer from the new tagged checkout. [Tag-switch commands](docs/platforms.md#codex-repository-plugin)
2. Open the target project in a new chat and ask “Upgrade this project's AEK
   pin to 0.6.0 and verify its setup.” The project keeps its previous workflow
   until this upgrade. For a linked installation, review the shared source
   before changing it. [Compatibility policy](docs/compatibility.md)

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
- [Evaluator isolation](docs/evaluation-isolation.md), [Codex permissions](docs/codex-permissions.md), [rollout observation](docs/codex-observation.md)
- [Contributing](CONTRIBUTING.md), [adapter development](docs/adapters.md), [security](SECURITY.md), [provenance](docs/provenance.md)

Licensed under [MIT](LICENSE).
