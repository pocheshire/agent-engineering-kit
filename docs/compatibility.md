# Compatibility and updates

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
Removing a host plugin or skill leaves installed projects on their pins.
See [installation and recovery](installation.md) for read-only overview and
preview, exact-pin restoration and explicit transaction recovery.
