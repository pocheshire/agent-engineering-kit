# Installation, upgrade and recovery

Let your agent open START_HERE.md and supply the target project. The installer is
an implementation detail; users can request setup in ordinary language.

## Vendored

```sh
python3 skills/agent-engineering-kit/core/aek.py install /path/to/project --mode adopt --strategy vendored
```

Use `--mode initialize` for an empty/new project. This installs instructions only.
It appends a managed block to AGENTS.md, stores a pinned runtime and baseline
hashes in .aek, and creates user-owned .aek/project.json and .aek/local.md. Inspect
the diff. The agent must fill discovered facts and review semantic conflicts;
a successful copy is not a completed architecture or product audit.

Repeat the same command safely. It must stop if it encounters conflicting managed
content. The original prose in AGENTS.md and local adaptations are retained.
The managed block is appended after the original bytes; an untracked AGENTS.md
need not be committed. An explicit whole-file immutability rule needs a scoped
owner decision. Do not patch the installer, omit its entry block or substitute a
README link to bypass that rule; such a result is not a valid installation.

For agent-led adoption or upgrade, check the applicable local rules against the
incoming contract. When there is no interaction, identifying the sources checked
and the finding is sufficient. Verify installation with the static audit, a diff
and an unchanged repeat of the CLI operation. For an interacting rule, exercise
the affected behavior. For shared policies or conflicts, record the source,
decision, consumers and verification. On upgrade, repeat the scenario that
exposed a known previous conflict. See [adapt project rules](../skills/agent-engineering-kit/core/MAINTENANCE.md#adapt-project-rules).

## Reconnect with retained adaptations

After Uninstall, explicitly request reuse of the saved settings:

```sh
python3 -IB skills/agent-engineering-kit/core/aek.py install example-project --reuse-adaptations
```

Select the desired installation strategy and its authorized source as for
adoption. AEK validates both `.aek/project.json` and `.aek/local.md`, preserves
their bytes, and appends the current marker after the original owner text.
An empty runtime directory is allowed. A stale marker, an incomplete pair,
unsupported schema, outstanding transaction or other managed content needs
reconciliation before the operation can proceed. Review the retained rules
against the selected pin and the current scope.

## Linked

Keep the KIT in a stable relative layout, for example sibling directories:

```sh
python3 agent-engineering-kit/skills/agent-engineering-kit/core/aek.py install project --mode adopt --strategy linked --source ../agent-engineering-kit/skills/agent-engineering-kit/core
```

The source is relative to the target project, not to the shell working directory.
Absolute machine paths are rejected. Hashes and version pin the source. Moving the
project alone or editing the shared source can invalidate it. Use vendored when
the layout cannot be guaranteed. Review dependency availability before adoption.
The source may be outside the project; relative does not mean contained. Local
filesystem isolation still applies. Linking adds project metadata and pointers,
so it cannot bypass a ban on all external reads or imported instructions.

Before calling a clean-room rule a conflict, distinguish product code and
dependencies from engineering tooling and filesystem access. Vendoring includes
MIT instructions and a Python helper. An explicit broad ban still applies; the
agent must describe the exact restricted action and ask only for a needed scoped
exception. It must preserve the project's product-source isolation.

## Audit and upgrade

```sh
python3 skills/agent-engineering-kit/core/aek.py audit /path/to/project
python3 skills/agent-engineering-kit/core/aek.py upgrade /path/to/project
```

Audit works as an agent review even before installation. The CLI's integrity
check reports “AEK is not installed”; the agent then assesses existing workflows
against the loaded KIT and reports strengths, gaps and adoption prerequisites.
No installation is performed. “Not installed” alone does not mean incompatible;
file-based findings also do not prove that product tests ran.
An interrupted linked transaction makes the source unavailable for inspection.
Audit reports the pending recovery and any independently observed project findings.
After explicit recovery, rerun Audit to determine which runtime files are missing
or changed.

First explicitly obtain a trusted newer KIT. Run Upgrade from its core. For linked
installs pass `--source` with the intended new relative source if it moved. Upgrade
compares old baseline, current runtime and incoming runtime. Vendored installs
keep a non-overlapping project-local runtime edit while applying the new snapshot.
Linked installs share a relative source: before switching sources, Upgrade stops
without writes if the old source has a local edit that the incoming source does
not contain, even when the release changed only VERSION. This protects a shared
checkout and its users. Keep the old pin until the change is resolved. Review the
old-to-new diff, then represent an intended project-specific change as an explicit
project adaptation, or carry it into an owner-controlled copy of the new release;
verify that copy and retry with its relative path as `--source`. Do not edit a
shared source or state just to bypass the conflict.
Upgrade also rejects downgrades, changed bytes under equal version precedence,
and unsupported adaptation schemas.

Upgrade checks the installed version's required runtime files before comparing
content. A missing required file is named in the error. Restore the exact
installed pin first, then retry Upgrade.

When an older installation upgrades to 0.3.0-rc.1 or later, Upgrade replaces
the exact legacy AEK block in AGENTS.md as part of the same transaction as the
pin update. The new block tells the agent to open the AEK workflow before
inspecting the implementation. The surrounding owner text and ordinary file
permissions are preserved. The current linked project's local entry explains
how to resolve the recorded source under the host and project access rules.
When a version changes this entry, Upgrade checks the old pointer and updates
it in the same transaction. An edited pointer or ambiguous managed block stops
the upgrade before any writes.

A major version transition additionally needs an authorized reviewed migration
and explicit `--allow-major`; the flag does not grant permission. Resolve the actual diff
manually; never delete state or force-install to conceal adaptations.

A preserved local runtime edit can make the static baseline audit fail after a
successful non-overlapping update. An applied upgrade returns `upgraded` with
code 0 and reports the separate `resulting_static_validation` and any
`integrity_findings`. Audit returns code 2 for failed installed integrity.
Review the local difference while retaining the upstream baseline hash.

## Overview and upgrade preview

```sh
python3 -IB skills/agent-engineering-kit/core/aek.py overview example-a example-b
python3 -IB skills/agent-engineering-kit/core/aek.py upgrade example-a --preview
```

Overview reports each explicitly listed project's pin, installation strategy,
integrity and availability. With `--source RELATIVE_CORE`, it compares the
recorded pin with the trusted comparison release. The source path is relative
to each project. Exit 0 means every requested assessment completed, including an
assessment that found AEK absent or found a known integrity issue. Exit 1 means
partial assessment. Exit 2 means invalid input or no assessable target.
Inspect each project's status and its comparison result.

Preview uses the same preflight as Upgrade. It lists planned managed paths and
their before/after hashes, changes to the runtime pin, retained differences and
expected static validity. A blocking condition returns code 2 and its reason.
After the applicable upgrade approvals, pass `--expect-preview PREVIEW_ID` on
the corresponding Upgrade to reject changed inputs. Supply the same source and
major-migration flag when applicable. The preview ID binds the observed files
and incoming bundle. Review semantic policy conflicts and changes in other
applicable instructions through the project rules procedure. Overview and
preview are read-only.

## Recover unavailable instructions

Tell the agent what stopped working and where your trusted local copy is. No new
product decisions or version change are implied. If no verified source is
available, the agent asks for its location and leaves the project untouched.

For an explicit request to restore missing vendored runtime files, the agent
can proceed directly once it verifies the trusted exact pin, the surviving bytes,
the full set of missing files and permission to write all of them. The restore
command fills every missing file in that runtime. A project approval requirement
still applies. Linked or global repairs and replacement of existing divergent
bytes follow the [Recovery procedure](../skills/agent-engineering-kit/core/MAINTENANCE.md#recover-an-unavailable-runtime).

Run the verifier from the current complete reviewed KIT, never a damaged runtime's aek.py.
An older pinned release is recovery data for `--source`; do not substitute its older
maintenance procedure for the currently loaded KIT's verifier.
The recovery source is relative to the target project:

```sh
python3 skills/agent-engineering-kit/core/aek.py restore /path/to/project --source ../trusted-aek/skills/agent-engineering-kit/core
```

Its version and entire file/hash manifest must match the installed pin. Missing
runtime files are restored; user-owned project.json/local.md, AGENTS.md, state and
connection strategy remain unchanged. Existing different bytes might be local
adaptations: recovery stops before any writes until their meaning is established.
For confirmed damage that the user authorized replacing, name each file explicitly
with `--replace aek.py` (or another pinned filename). The operation never executes
the damaged file to verify itself.

Linked recovery restores the original relative source. If writing that dependency
is authorized, add `--allow-linked-write`; otherwise the agent asks for that scope.
A matching source/version alone grants no external write permission. The pin
does not record the previous mode of a missing file. On POSIX, Restore creates
the missing file with owner-only permissions (`0600`) and preserves ordinary
permissions on existing files it replaces. For a shared linked source, verify
read access for the intended users separately under its access policy. For global
skills with an installation receipt, run `python3 scripts/install_skill.py --repair`
from the exact reviewed release. Its source must match every receipt hash;
confirmed damaged files need, for example, `--replace core/ENTRY.md`.
A different or newer release cannot repair an old pin merely by sharing a name.
Do not delete state/receipts, force reinstall, fetch remote code silently or switch
installation strategy to conceal an unavailable dependency.

Verify audit, preservation and applicable project checks after recovery. Audit is
still read-only; a repair request separately authorizes its bounded writes.

## Recover an interrupted operation

Use the complete reviewed kit and explicitly authorize recovery for the affected
installation. After process termination, the transaction record distinguishes
an operation that still needs rollback from a committed operation with cleanup
remaining. Run the command that matches the original scope:

```sh
python3 -IB skills/agent-engineering-kit/core/aek.py recover-interrupted example-project
python3 -IB scripts/install_skill.py --recover-interrupted --skills-dir example-skills
```

For a linked-source transaction, use a project with the same pin and add
`--allow-linked-write` only with authority to recover the shared directory.
The physical source is shared across its project paths. Recovery returns
`rolled_back`, `committed` or `unchanged`. A busy destination, unknown record,
missing backup or foreign file change requires inspection before retrying.
Preserve the record and backup for that inspection. Audit and overview can show
the pending operation without changing it.

The standalone installer stops before moving an installed skill when it cannot
remove the old copy safely. If explicit recovery identifies a permission
problem in a committed backup left by an earlier installer, inspect the
journal and confirm the named path is part of that backup. On POSIX, the owner
can restore write access to the named directory by adding only the owner-write
bit. On Windows, the owner can clear the read-only attribute on the named backup
file while preserving its contents. Run the same explicit recovery command again.

An orderly interrupt reports code 130. The installer rolls back before commit
or keeps a verified completed commit. A second interrupt or a filesystem error
can leave work for explicit recovery. AEK serializes its own cooperating writes
and checks for foreign changes at transaction boundaries. Independent writers
can still race a filesystem replacement itself. The recovery guarantee covers
process interruption on the available filesystem. Power-loss durability, disk
loss and backups already lost by older installers are outside that guarantee.

On Windows, project writes, including initial installation, require a local
project volume, a usable volume and directory identity, and access to a
system-wide mutex. AEK rejects a remote or unidentified project volume before
creating its transaction files. Cooperating processes on the same machine
share the mutex. Linked recovery checks the project pin without creating a
lock file in the project.

`aek.py uninstall TARGET` removes unchanged managed files and its AGENTS marker.
User-owned adaptations remain. Removal refuses modified managed content.

## Verification categories

Static audit checks integrity and availability. The agent separately reviews real
commands, authority, routes, consumers and evidence. Product tests remain project
specific. Evidence supplied to `check-evidence` is a consistency check of a report,
not proof that a command executed; preserve the raw logs and revision too.

For global skills and native plugin mechanisms, see [platforms](platforms.md).
