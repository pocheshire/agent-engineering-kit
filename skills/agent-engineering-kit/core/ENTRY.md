# Agent entry

Identify the target and permitted scope. Before product files, read the pinned
[Authority and trust section](CONTRACT.md#authority-and-trust), scoped project
instructions and local adaptations. The installed entry resolves the project
pin through its state and checks access to a linked source.

- **Project work.** Read the [task router](ROUTES.md#task-router) and the selected
  procedure. With shell tools, `sed -n '/^## Task router$/,/^## /p' ROUTES.md`
  returns the starting table. Open further sections when their trigger applies.
- **Audit this installation.** Use the permitted pin's [Audit section](MODES.md#audit).
- **Setup or maintenance.** Use this complete kit. Read VERSION, the
  [setup rules](MODES.md#setup-modes) and the selected operation. Use this kit's
  verifier even when an older release supplies the pinned data. Report the
  verifier version and checks.

| Request | Read now |
| --- | --- |
| Prepare a new project | [Initialize](MODES.md#initialize) |
| Connect AEK to an existing project | [Adopt](MODES.md#adopt) |
| Check setup or readiness | [Audit](MODES.md#audit) |
| Update an installed project | [Upgrade](MODES.md#upgrade) |
| Restore the installed pin | [Recover an unavailable runtime](MODES.md#recover-an-unavailable-runtime) |

If the target or intent is missing, ask one visible question in the user's language.
For a known project with unclear intent, ask whether to audit or adapt it. Put
the question in the reply if the question tool cannot confirm delivery. Wait for
the needed decision before dependent writes.
