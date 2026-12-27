# Agent entry

## Project work

The rules of one project may restrict a shared change. **Each participant**,
including a reviewer or a returning worker, starts with instructions for
**all known projects** before using product content from **any** of them.
In an ordinary chat follow this order yourself. If the owner requested
[strict access control](#strict-access-control), check host support first.

If the owner asks for a project-local assessment only, inspect the
permitted local rules and metadata. Report what they show and leave
the linked runtime unverified. Stop without requesting or opening it.

Check host permissions and project rules before each read. If a required
path is blocked, **ask the owner in chat to resume with read access**.
Name the exact path and explain which decision depends on it. Respect
restrictions on command approvals. The owner may be able to resume in
a session that already permits the read.
If the owner agrees and a restriction remains, explain how to resume
with the necessary access. Wait for actual access without asking again.
Do not probe a closed source, including via `audit` or `overview`.

Read the pinned rules in place once allowed. A pasted copy or another
installation could give you a different revision. For other required
material, ask for a different form only if the project accepts it.

1. Use paths and metadata to find each project's `.aek/ENTRY.md` and
   applicable rules. Read the scoped instructions including `AGENTS.md`,
   `.aek/local.md` and `.aek/project.json`. For a linked source, resolve
   `source` in `.aek/state.json` from that project root. For each pin read
   this entry and [Authority and trust](CONTRACT.md#authority-and-trust).
   Inspect the actual output and retrieve missing text, even on exit code 0.
   Read any required instructions that local files point to. A link
   alone may not show which paths are restricted.
2. With those texts in hand, separately read each [task router](ROUTES.md#task-router)
   and the linked procedure for the request. From a pinned directory,
   `sed -n '/^## Task router[[:space:]]*$/,/^## /p' ROUTES.md` prints the table.
   Check for its rows before following the links.
3. Only now start product discovery or assign product work. A search, a
   partial read, hashing files and running code all access content. Keep
   them out of instruction requests, including parallel calls. If a new
   project appears, pause dependent work, apply the same steps there and
   reconsider the affected decisions.

If you started early, disclose the gap, read the missing rules and recheck
affected conclusions. This cannot establish that the original order was
followed.

## Strict access control

Only a verified external host can enforce the order above. From session
start it must restrict each participant to metadata and instructions
across all access paths, including attachments, tools and child processes.
It can open that participant's permitted product reads only after full
delivery of the required texts for every project. Other participants and
write permissions stay restricted. Cover new projects before accessing them.

If the requested protection is missing, unverified or interrupted, stop.
Explain the gap and wait for verified protection or the owner's explicit
choice to continue in ordinary chat. If product content arrived too soon,
strict work needs a clean session. Project rules apply in either case.

## Setup and audit

- **Audit a project.** Follow [Audit](MODES.md#audit) with the permitted
  pin or the trusted kit appropriate to the assessment. An absent installation
  still permits a readiness review.
- **Setup or maintenance.** Use the complete trusted kit, even for an
  absent or damaged project pin. Read VERSION, the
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

If the project is unclear, ask which one. For a product request missing its
intent, ask what result the owner wants and where the change should stop.
Only for unclear setup work, ask whether to audit or adapt the project.
Keep known answers. Ask visibly in the user's language and wait before
taking the dependent action.
