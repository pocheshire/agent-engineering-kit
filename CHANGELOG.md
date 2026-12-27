# Changelog

## 2.0.0

- **Breaking workflow change.** By default, changes start with discovery
  and an interview. Confirm the scenario and settle material questions before
  the first specification draft, even with a complete brief. A local
  correction or isolated, reproduced bug can skip the interview,
  specification and plan only with explicit consent to that proposal.
- Explain the solution before listing requirements. Divide the plan into
  stages with observable results and dependencies. See the [worked export](skills/agent-engineering-kit/core/DOCUMENTATION.md#worked-interview).
- [Review](docs/workflows.md#review-the-result) each promised outcome separately.
  Explain which material findings remain open, what resolved earlier
  objections and whether the evidence is sufficient for acceptance and release.
- [Upgrading to 2.0.0](docs/compatibility.md#upgrading-to-200) requires an
  authorized major migration. Existing projects keep their pins until upgraded.
  The CLI commands and state formats stay the same.
- Starting at `2.0.0-0`, including prereleases, the [matching installer](docs/compatibility.md#project-entries-in-200)
  updates both `.aek/ENTRY.md` and the AEK block in `AGENTS.md` for
  vendored and linked projects. Earlier pins keep their original entries
  and blocks.
- Each participant reads [all applicable project rules](docs/workflows.md#before-the-first-search)
  before searching or assigning work in any project. This includes giving
  the owner a review request to forward. A restricted linked source requires
  actual read access for product work. [Strict control](docs/workflows.md#strict-control-of-product-reads)
  depends on the host.
- [Consent to simplify](docs/workflows.md#when-a-correction-can-be-simpler)
  leaves local approval requirements in force. Progress updates and
  [handoffs](docs/workflows.md#hand-off-a-task) distinguish observed results,
  reported outcomes and checks still open on the delivered revision.

## 1.1.0 — 2026-12-25

- Check [specification readiness](skills/agent-engineering-kit/core/DOCUMENTATION.md#specification-readiness)
  before sharing the first text or link. Investigate assumptions, resolve material
  choices and use counterexamples to find gaps in acceptance criteria.
- Apply the same check to supplied drafts and resumed work. The first ready
  specification defaults to 1.0, In review. Explicit requests for interim
  drafts and existing project conventions still apply.
- The [TSV example](skills/agent-engineering-kit/core/SPEC_EXAMPLE.md#r3)
  now checks that a late error leaves the output empty, including the header.
  See the [trial results and limits](docs/validation.md#110-specification-readiness).

## 1.0.0 — 2026-12-24

- Project overview and Upgrade Preview show what will change before an upgrade.
  Moving from 0.x requires explicit major-version approval. Restore uses the
  exact installed pin. Reconnection can reuse preserved project adaptations.
- Project and standalone skill maintenance support explicit recovery after
  interruption. Windows upgrades coordinate state replacement with linked
  recovery through a project pin lock.
- Generated project hints direct the session to the pinned entry and authority
  rules before product files. Upgrade refreshes the managed hints for both
  vendored and linked projects.
- Check primary sources and weigh the strongest supported arguments on both sides
  of material factual claims and technical proposals before acting. Reassess
  conclusions when evidence, reasoning or conditions change.
- Continue feature preparation after requirements answers and on resumption.
  Before implementation, confirm the specification and plan decisions and the
  applicable gate. Include a separate release recommendation with patch acceptance
  readiness.
- Workflow summaries keep unresolved review requests visible and distinguish
  insufficient or unstable repeated results. Read the [migration guide](docs/compatibility.md)
  and the [validation scope](docs/validation.md#100-qualification).

## 1.0.0-rc.6 — 2026-12-24 (unpublished prerelease candidate)

- Carry the feature route across requirements answers and resumption. Present
  and separately approve the specification and its bound plan before gated
  implementation.
- Give a release recommendation alongside acceptance readiness in each patch
  handoff. Briefly explain the material reasoning on both sides of a technical
  decision and any change of conclusion.

## 1.0.0-rc.5 — 2026-12-24 (unpublished prerelease candidate)

- Check primary sources and weigh the strongest evidence on both sides of
  material factual claims and technical proposals. State when the evidence
  favors rejecting a proposal and revise the conclusion when material evidence
  changes. [Behavioral checks](docs/validation.md#evidence-based-technical-decisions)

## 1.0.0-rc.4 — 2026-12-24 (prerelease)

- Project entry hints put the pinned entry and authority rules before product
  discovery. Project Upgrade replaces the managed hints for both vendored and
  linked projects. [Validation](docs/validation.md#100-rc4-qualification)

## 1.0.0-rc.3 — 2026-12-24 (unpublished qualification candidate)

- Windows project maintenance uses a system-wide pin lock. Project Upgrade
  can replace the existing state file while remaining coordinated with linked
  recovery. [Windows requirements](docs/installation.md#recover-an-interrupted-operation)
  · [Validation](docs/validation.md#100-rc3-qualification)

## 1.0.0-rc.2 — 2026-12-24 (unpublished qualification candidate)

- Project and global-skill lifecycle operations record interrupted changes for
  explicit recovery. Use `aek.py recover-interrupted` for a project or
  `install_skill.py --recover-interrupted` for the standalone skill.
- The standalone installer checks cleanup access before moving an installed
  skill. Explicit recovery can finish a committed backup after the owner
  restores the required permissions. [Recovery](docs/installation.md#recover-an-interrupted-operation)
- Project Upgrade stops when a required installed file is missing. Restore
  it from the exact trusted pin before retrying. An explicit
  `install --reuse-adaptations` reconnects a project with its saved local rules.
- `overview` reports pin and integrity status for explicitly named projects.
  `upgrade --preview` shows the proposed managed changes and upgrade blockers
  before applying anything. [Installation and recovery](docs/installation.md)
- `work next` reports open review requests and their original attempt IDs until
  each request has an explicit resolution. Existing history and digests remain
  readable. Current independent review still applies when the task requires it.
- `work stability` requires at least two comparable live observations. It
  returns 0 for `stable`, 1 for `insufficient` or `unstable`, and 2 for invalid
  or incomparable input. Scripts that accepted any valid evaluation on exit 0
  should read the reported status and handle exit 1.
- The project entry opens the task router and one applicable procedure. The
  connection guide shows how to verify the installed pin and observe activation
  in a fresh session.
- Handoffs carry the pinned rules, approval references, checks, open review
  requests and cumulative budgets in the existing task or conversation.
- The [offline comparison tools](docs/program-evaluation.md) check evaluation
  records, repeat outcomes and budget accounting for ordinary Codex, AEK 0.6.0
  and the candidate. Live trials and release acceptance require separate evidence.

## 0.6.0 — 2026-12-21

- Use Discovery Loops by default for substantial tasks, including solo and
  resumed work. For smaller tasks, use them only on request. Test a prediction
  before making a change and check the result against the original goal.
- Make delegated work visible to reviewers. When integration reveals a
  discrepancy, explain what would confirm or rule out the suspected cause
  before running or assigning the diagnostic check.
- Carry findings and cumulative usage across handoffs. Track attempts
  separately from elapsed time.
- Existing projects keep their pinned workflow until an authorized upgrade.
  This update adds no commands and leaves data schemas unchanged.

## 0.5.3 — 2026-12-09

- Keep presented and approved specification/plan files unchanged. Record
  decisions, progress and checks in the existing conversation, task or handoff;
  clarify presentation-time status and the effect of any byte change on IDs.
- Link both small-change and bugfix endings to the existing patch handoff.
  Include brief examples of separate acceptance and release verdicts.
- Explain that one `work next` history binds one unchanged JSON task object.
  After an approved requirements change, preserve the original records and
  continue manually with cumulative usage, original limits and open findings.
- Make installed `work next --help` self-contained, including an executable
  two-attempt example. Verify it in vendored, linked and standalone installs.
  Record schemas, digest algorithms and runtime dependencies are unchanged.

## 0.5.2 — 2026-12-09

- Use real examples when they clarify requirements, distinguish possible
  outcomes or support verification. Inspect the evidence, cite the source in
  the relevant question or check, and label hypothetical scenarios.
- Start the interview for a substantial task with the intended outcome when
  it still needs the owner's definition. Reuse an existing description and
  follow up on material gaps before drafting. A bounded change with a clear
  outcome stays on the direct route.
- Add the AEK privacy policy and link it from the plugin listing metadata.

## 0.5.1 — 2026-11-28

- Resolve product choices before the first feature specification. Check approval
  of the exact specification before planning, and of the plan bound to that
  specification before implementation. Recheck both when resuming work.
- Trace acceptance through each affected consumer. Preserve checklist IDs and
  existing decisions when task numbering changes.
- Tie independent review to the delivered revision. In the final reply and
  handoff, state whether to accept the patch and which checks still gate release.
- Keep bounded changes on the short route when another kit supplies platform
  guidance. Existing projects can upgrade their vendored or linked pin.

## 0.5.1-rc.9 — 2026-11-28

- State whether the delivered patch is ready for acceptance, with the evidence
  and required independent review for that revision. Identify the checks that
  still gate release in the final reply and any handoff document.

## 0.5.1-rc.8 — 2026-11-28

- Recheck relevant alternate outcomes after each requirements answer. Ask about
  material acceptance choices still open before writing the first feature draft.

## 0.5.1-rc.7 — 2026-11-28

- Ask the owner about unresolved product choices before the first feature
  specification draft. Present each file revision with its full specification
  ID and verify the approved revision before drafting or assigning its plan.

## 0.5.1-rc.6 — 2026-11-28

- Recheck the AEK route before the first product edit when another kit supplies
  platform guidance. A first user journey with unresolved behavior enters
  feature preparation. A bounded adjustment with a defined result stays direct.

## 0.5.1-rc.5 — 2026-11-28

- Check the owner's decisions on the presented specification and its implementation
  plan before starting a two-phase feature. The offline `work gate` command binds
  the plan to its specification and detects changed files on handoff or resumption.

## 0.5.1-rc.4 — 2026-11-27

- Update verified checklist items in place. Put supporting checks in the
  requested evidence location or the handoff.

## 0.5.1-rc.3 — 2026-11-27

- Require a decision about the observed discrepancy before applying an earlier
  specification to a working tree whose current contract differs.

## 0.5.1-rc.2 — 2026-11-27

- Reconcile current and approved requirements before resuming affected work.
  Renumbered tasks retain their approval when their expected result is unchanged.
- Surface missing delivery checks for individual consumers during requirements
  review and distinguish them from unresolved product choices.

## 0.5.1-rc.1 — 2026-11-27

- Route ordinary project work through the vendored runtime entry and task
  router. The installed pointer reserves baseline hashing and the audit helper
  for installation audits and integrity checks.
- Preserve each open decision's alternatives, units and scope in the approval
  message, including the starting event for a time limit.

## 0.5.0 — 2026-11-26

- Add four Codex workflow entry points backed by the installed project's rules.
- Ship a versioned specification template and example, including normalization
  of supplied specifications, approval summaries and a coverage review before
  implementation.
- Support additional source suffixes in the evaluator's trusted configuration.

## 0.4.5 — 2026-11-19

- Each of the ten development routes names the first source to read and when
  to expand the search. The startup entry is shorter, with maintenance
  procedures in a separate manual and workflow sections loaded as needed.
- Delegate newly independent work after integration, review and resumption.
  Workers read the pinned authority rules before project sources.
- Keep routine handoffs short. During Adopt and Upgrade, check the local rules
  that interact with the kit and exercise affected consumers.
- Audit installed projects using their verified pin. Linked installations gain
  a local entry that handles read permissions. Recovery can directly restore
  explicitly requested missing vendored files from an exact trusted source,
  subject to project approval rules.
- Estimate run counts and token use before behavioral trials. Start with the
  smallest sufficient sample and ask the user before expanding it.

## 0.4.2 — 2026-11-17

- Update the Codex plugin listing and skill card with AEK branding, clearer
  descriptions, and starter prompts for setup, adoption, and read-only audits.

## 0.4.1 — 2026-11-16

- Default to read-only subagent review of draft plans for substantial tasks and
  delegate independent implementation items after plan approval when appropriate.
  The lead scopes assignments, weighs quality, time and total cost, and verifies
  the integrated result.
- Request draft-plan review directly in the managed project entry so hosts
  requiring an explicit project instruction receive it at startup.
- Tie discovery pauses to decisions that change behavior, scope or verification.
  Add routing probes for stale indexes, indirect consumers and missing sources.

## 0.4.0 — 2026-11-12

- Add proportionate writing and maintenance rules for specifications, system
  references, how-to guides and decision records within the single core.
- Adapt requirements interviews around consequential gaps and existing answers;
  support grouped questions and explicit deep interviews without metric rituals.
- Extend human-readable task descriptions to any tracker or local file, including
  technical audiences, precise acceptance cases and evidence-based readiness.


- Choose a delivery route before creating process artifacts. Direct edits and
  bounded changes no longer require specification and plan approvals by default;
  substantial features, high-impact changes and setup retain the two-phase path.
- Integrate task routing, small-change delivery, red-test bugfixes, two-phase
  features, focused specification interviews and human-readable QA tickets into
  the single self-contained core. Preserve stricter applicable project rules.
- Replace the exact 0.3 managed AGENTS.md block during upgrade, preserving owner
  text and prior-version audit/recovery behavior. No installed project changes
  until an authorized upgrade. See docs/validation.md for scoped CLI observations; Desktop and broader route
  coverage remain unverified.

## 0.3.1 — 2026-11-11

- Use a shared rule map in Adopt and Upgrade to reconcile AEK with a project's
  existing approvals and authorization rules. Keep common decisions in one
  source and verify the adapted workflow in a fresh project session.

## 0.3.0-rc.2 — 2026-11-11 (candidate)

- Map AEK rules to existing project approvals, authorities, and shared routes
  during Adopt and Upgrade. Verify the reconciled workflow in a fresh session.

## 0.3.0-rc.1 — 2026-11-11 (candidate)

- Introduce Spec-Driven Development for project changes. Ask material questions
  before and after read-only discovery, then obtain separate approval of the
  specification and the execution plan before edits or delegation.
- Show a compact plan with dependencies, owners, available model and effort
  choices, and verification. Keep both approvals for small changes and allow a
  single executor where the task and review requirements permit it.
- Keep approval bound to the presented revision. Reopen the affected stage when
  requirements or the execution plan materially change.
- Load the development workflow through the managed AGENTS.md block before
  implementation reads. Upgrade migrates the exact legacy block with the runtime
  pin and preserves owner text and file permissions.
- Have delegated workers read the AEK entry and full pinned contract in their
  first tool call. Verify the read order, approved model profiles and lead
  acceptance in two local Codex Desktop project chats.

## 0.2.1-rc.1 — 2026-11-10 (candidate; validation pending)

This candidate starts remediation of findings F1–F8 from the 0.2.0 audit. It is
not a stable release or a replacement for the historical 0.2.0 acceptance record.

- F1: prevent stale cached runtime bytecode from executing after exact restore.
- F2: reject aliased and overlapping filesystem scopes in generated permissions.
- F3: validate newly referenced runtime resources before Upgrade writes.
- F4: preserve existing instruction-file bytes and permissions through install and
  uninstall.
- F5: bind evaluation receipts to the exact prepared view and reject mutations.
- F6: use one tracked publication inventory for the release gate and ZIP, reject
  reserved tracked paths, and retain Git-free validation.
- F7: clarify the different adaptation outcomes for vendored and linked upgrades.
- F8: require the final handoff to state independent-review status accurately.

Candidate implementation and acceptance evidence remain in progress; the 0.2.0
validation report and its historical result are unchanged.

## 0.2.0 — 2026-11-09

- Add bounded Review → Repair → Validate, durable checkpoints, cost-aware roles,
  optional native Goals and pilot-first modernization to the canonical core.
- Add offline task/attempt/delegation/modernization validation and live repeat
  aggregation, including current-revision checks, cumulative budgets, unresolved
  findings and required independent review receipts.
- Add staged actor/evaluator views, explicit Codex permission-profile generation
  and privacy-preserving capture of observed rollout configuration and usage.
- Preserve exact recovery of original seven-file 0.1 pins; Upgrade adds the new
  self-contained runtime without overwriting non-overlapping adaptations.
- Keep static, installation, behavioral, native client, runtime and catalog
  evidence separate. See the versioned validation report for actual coverage.

## 0.1.1 — 2026-11-09

- Show an actual short check-or-adapt question when a known project's setup intent
  is missing; retain explicit intent without another interview.
- Continue read-only readiness review when AEK is not installed, separating it
  from installed integrity and product test evidence.
- Scope clean-room conflicts to concrete actions and authority. Explain external
  relative linked sources without bypassing filesystem or imported-content bans.
- Diagnose old-version reports by the loaded source; distinguish global skills,
  native plugins, portable checkouts and project pins.
- Preserve existing AGENTS bytes with the supported append; prohibit installer
  bypasses and substitute entrypoints. Keep verification scratch within task
  authority and show a concrete next-step question when adoption is blocked.
- Check target read limits before loading external KIT files. Recognize the
  installed AEK entry even when the user supplies an older pinned source.

## 0.1.0 — 2026-11-09

First stable release for the validated portable and Codex CLI channels.

- Enforce strict SemVer ordering, pinned version identity, no same-version content
  replacement, and adaptation-schema preflight before Upgrade.
- Restore unavailable/corrupt runtime from exact trusted pins without repinning;
  require explicit replacement for confirmed damage and explicit linked-source
  write scope.
- Validate complete global skill identity and license notices; add receipt-pinned
  repair and preserve backups if an I/O rollback cannot complete.
- Clarify recovery intent and evidence reporting. See the current
  [validation report](docs/validation.md) for execution and review boundaries.

## 0.1.0-rc.1 — 2026-11-09

Initial public release candidate: portable entry, four setup modes, shared
engineering contract, vendored/linked installation, conflict-aware upgrades,
Codex global skill and plugin adapters. This prerelease's original
[validation boundary](https://github.com/pocheshire/agent-engineering-kit/blob/v0.1.0-rc.1/docs/validation.md)
remains available with its tag; it did not claim stable acceptance.
