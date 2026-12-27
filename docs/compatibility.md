# Compatibility and updates

## Upgrading to 2.0.0

The [2.0.0 workflow](workflows.md#select-a-workflow) changes when an
agent must wait. A complete brief still requires a confirmed scenario before
drafting. Even a typo or an isolated, reproduced bug needs explicit consent
to skip the separate interview, specification and plan. An unattended task
that used to continue may now pause. Under the [version policy](../skills/agent-engineering-kit/core/MAINTENANCE.md#upgrade)
this requires a major release and a reviewed, authorized migration.

Updating a plugin or standalone skill leaves project pins in place.
A linked source inside that installation can still change or disappear.
[Check those dependencies first](#protect-linked-projects).
Review each project's local instructions
before its upgrade. For example, a rule that lets the first request authorize
a typo fix needs a decision about consent. Record that decision at the source
and check it through an affected project. Keep stricter requirements.

The CLI commands, state formats and recovery procedures are unchanged.
Upgrade rejects changed content at the same version precedence.

For a shared task, each participant needs the complete instructions for
all known projects before accessing product content or assigning work
in any of them. A restricted linked source can therefore delay work even
in an accessible project.
[Ordinary chat](workflows.md#before-the-first-search) follows this rule by
instruction. [Strict control of reads](workflows.md#strict-control-of-product-reads)
requires separate host support.

### Protect linked projects

Before replacing or removing a skill, plugin or checkout, check the
`source` of each linked project in `.aek/state.json`. Resolve the path
from the project root within the permitted scope. A link into the skill
directory or plugin cache can break when its contents change. Upgrade
needs the original core even when you supply a new source.

If a project depends on that directory, keep it intact. Prepare a stable,
versioned copy of the exact old core and verify every file against the pin.
With approval, [preview and apply](installation.md#overview-and-upgrade-preview)
the switch using the same project-relative `--source` for both commands.
Only the recorded path should change. Audit the project and check that the
resolved path reaches the new location. Repeat for every dependent project
before retiring the original directory. If you cannot verify a dependency,
keep its source in place.

### Project entries in 2.0.0

Starting at `2.0.0-0`, including prereleases such as `2.0.0-rc.1`, the
installer selects a new AEK block in `AGENTS.md` and a new `.aek/ENTRY.md`
for each strategy. Build metadata does not affect the choice. Earlier
pins retain their original blocks and entries. Use the matching older
release when reproducing an earlier installation.

Both new entries explain how to request a blocked rule before showing
the first command. The project block includes the same decision in case
the entry itself is unavailable. These instructions leave host permissions
unchanged.

Use the incoming kit's `aek.py` for installation and upgrade. An older
installer given a newer `--source` can write the wrong block or entry.
The matching verifier checks both on audit. Repeat installation, upgrade,
restore and uninstall stop until any mismatch is resolved.

For a migration from `1.0.0` or `1.1.0`, include the block replacement in
the authorized migration plan. Use `--allow-major` for both
[preview and upgrade](installation.md#overview-and-upgrade-preview).
For either strategy, expect changes to `AGENTS.md`, `.aek/ENTRY.md` and
`.aek/state.json`. The installer preserves local settings and all bytes
around the block, including line endings.

### Vendored entry in 2.0.0

The [vendored entry](installation.md#reading-the-installed-instructions)
shows how to read the project and pinned instructions, then the task router
and selected procedure. The migration also updates the changed files in
`.aek/runtime/`.

### Linked entry in 2.0.0

For product work with restricted access, the agent's first question requests
read access to the path resolved from `.aek/state.json`. It keeps the linked pin
and waits for actual access before opening the source, reading or editing
product files or assigning product work. With access it follows the same
reading order as a vendored project. A [local-only assessment](installation.md#linked)
excludes commands that access the linked source and reports the limits of
the available evidence.

Keep the old source intact. Pass a separate project-relative `--source`
for both preview and upgrade. The migration changes the three project files
above and leaves both source directories untouched. A switch to a different
path with the same version and identical runtime bytes changes only
`.aek/state.json`.

## Version history

Version 1.1.0 updates the instructions, template and example for engineering
specifications. The CLI, managed entry, 14 core file names and state formats
stay the same as in 1.0.0. A current approval remains valid for the exact
applicable revision, including a specification numbered below 1.0.
Use [Upgrade Preview](installation.md) before updating each project pin.
For linked projects, keep the old source intact and select a separate
1.1.0 checkout as the new source.

In 1.0, `transaction.py` is part of the complete kit beginning with
`1.0.0-rc.1`. Its requirement follows the pin version. Older pins keep the
file sets and managed entry bytes defined by their own release. Upgrade can
migrate those pins with the applicable major approval. Restore uses their
exact existing manifest.

The managed entry hints for vendored and linked projects change in
1.0.0-rc.4. Earlier candidate pins retain their original managed bytes.
Review the entry changes in Upgrade Preview before applying the migration.

Windows project installation, upgrade and recovery require a local volume with
a readable volume and directory identity and access to the system-wide pin
mutex. Network project directories and volumes without a usable identity are
outside that write scope. See [interrupted operation recovery](installation.md#recover-an-interrupted-operation)
for the lock and linked recovery behavior.

Version 0.6.0 introduces [Discovery Loops](workflows.md#discovery-loops)
for substantial tasks. Smaller tasks use them on request. Existing projects
keep their pinned rules until you upgrade each project. An upgrade from
0.5.3 changes the instructions while retaining the same 13 core file names,
project state schema and workflow record formats. Task history needs no migration.

Version 0.5.0 adds two pinned files, SPEC_TEMPLATE.md and
SPEC_EXAMPLE.md. Earlier installations retain their original required resources.
Workflow selector entries ship with the native plugin. Global installation
still copies one self-contained setup skill. Each project's pin has its own
update lifecycle.

AEK uses semantic versions. Before 1.0, minor releases may change the contract;
read the changelog. Prerelease tags remain historical candidates; 0.1.0 is the first stable release for the validated channels.
Version 0.2 adds WORKFLOW.md and workflow.py to the self-contained core and a
separate version-1 workflow record format. The current verifier accepts original
seven-file 0.1 pins for exact recovery and three-way Upgrade. It never adds the
new files during recovery. Upgrade adds them only with the new version, while
retaining non-overlapping local changes and stopping on shared-file conflicts.
Project state/adaptation schema remains 1; optional records are not required for
ordinary development and are not rewritten by the installer.
State files have an explicit schema. Unsupported schema versions must fail closed.

Stable 0.4.0 additionally requires DOCUMENTATION.md in its ten-file core. The
nine-file 0.4.0-rc.1 candidate remains valid for exact recovery; Upgrade to 0.4.0
adds the writing rules and revises routes. Historical recovery does not add files
from a newer release. No project-state schema migration is needed.

The 0.4.1 managed project entry requests draft-plan review by a subagent on
substantial tasks, subject to host capabilities, project rules and cost.
Upgrade migrates the exact prior entry and preserves surrounding owner text.

Version 0.4.5 adds MAINTENANCE.md to the eleven-file core. Upgrade migrates
the managed AGENTS block and the linked project's local entry, preserving text
around the block. Existing project-state and adaptation schemas stay at 1.

Vendored projects pin a runtime snapshot. Linked projects pin a relative source,
version and hashes; moving or modifying that source can make it unavailable.
Fetch a new release explicitly, review the diff and run Upgrade. Vendored three-way
comparison can retain a non-overlapping project-local runtime edit while
applying the incoming snapshot. Linked Upgrade must also switch the shared source
pointer. It stops without writes if an old-source edit is absent from the incoming
source, even when only VERSION changed upstream. Review the change and either
keep the old pin until resolved, represent an intended project-specific change
as an explicit project adaptation, or copy the new release into an owner-controlled
source, carry the adaptation there, verify it, and retry with that source. Do not
alter a shared checkout or force the pointer past the conflict.
Keep project adaptations in `.aek/local.md` and `.aek/project.json`. Do not
automate forced merges.
Global skill updates affect future setup sessions, not already vendored projects.

Upgrade compares strict SemVer precedence (numeric prerelease components, build
metadata excluded). It refuses downgrades and different content at the same
precedence. Unsupported state/adaptation schemas fail before writes. Major
transitions require an explicitly reviewed migration. These checks do not replace
semantic review of contract changes.

Recovery restores exact pinned bytes from a trusted complete release and
preserves versions. Upgrade stops before applying if it detects an absent
required file. Use Restore for missing files and explicitly authorize any
replacement of existing divergent bytes. A linked source outside the project
requires its own write authority.

Uninstall removes unchanged managed content and the AEK marker and preserves
user-owned adaptations. Install can reuse those settings by explicit request.
Before removing a host plugin or skill, [protect linked projects](#protect-linked-projects)
that use its files. Vendored projects keep their own copies.
See [installation and recovery](installation.md) for read-only overview and
preview, exact-pin restoration and explicit transaction recovery.
