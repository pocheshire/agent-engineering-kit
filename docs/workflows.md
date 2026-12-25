# Working with AEK

## Select a workflow

Two-phase features use separate decisions on the specification and the plan
before the first implementation edit. When project sources leave a material
product choice open, the agent asks before the first specification draft.
After your answer, it checks [specification readiness](#when-a-specification-is-ready).
Each approval request for a new or revised feature specification file includes
its path, version and full `spec_id`. After approval, the agent checks for `ready_to_plan`
before drafting or assigning the plan. The project-pinned `aek.py work gate`
compares current files with the previously approved version identities. The
[feature approval check](../skills/agent-engineering-kit/core/WORKFLOW.md#feature-approval-check)
shows the commands, how to reuse an existing decision and where an execution
host can restrict writes. Independent technical review of a shared contract
uses the resulting patch and its actual checks.

Keep a presented specification or plan unchanged while it awaits a decision or
serves as an approved input. Its status remains the status at presentation;
record the owner's decision and progress in the existing conversation, task or
handoff. No separate progress file or snapshot is required. An intentional edit
to that file, even a checkbox or typo, changes its ID and needs the applicable
decisions before the next dependent transition. Ordinary mutable documents keep
their normal editing workflow.

At delivery the agent gives its recommendation on accepting the exact patch
within the agreed scope, followed by the checks still needed for release.
For example, a handoff might say “Ready for acceptance. Both API paths passed
the agreed tests and the reviewer verified this revision. Hold release until
the project's Windows CI job passes.” The same verdict appears in the final
reply and any delivered handoff document. Optional follow-up checks can be
listed separately when useful. For a small patch, one sentence may suffice:
“Ready to accept this copy edit after the spelling and link checks; the project
requires no further release checks for documentation-only changes.”
[Patch handoff](../skills/agent-engineering-kit/core/CONTRACT.md#patch-handoff)

| Goal | Codex skill | Result |
| --- | --- | --- |
| Write or reconcile a specification | `aek-spec` | Versioned document, proposed changes and approval summary |
| Deliver a substantial feature | `aek-feature` | Accepted specification, separately approved plan and integrated checks |
| Make a small change | `aek-small-change` | Focused diff and proportionate verification |
| Repair a defect | `aek-bugfix` | Relevant reproducer before and after the change |

The native entries in 0.5.0 follow the same project pin and
scope as a request in ordinary language. An older pin retains its procedures
until the project upgrades. Portable and global setup keep their existing entry.

Ask for the outcome in ordinary language: “Fix this regression and verify its
consumers”, “Modernize this one workflow while preserving its output”, or
“Continue from the last verified checkpoint”. Installed project instructions
route development; the setup skill does not need to activate for every edit.

### Enforcing the boundary in an execution host

For a feature that must be technically unable to edit the product during
preparation, start its agent with a read-only product checkout. The host can
accept drafts in chat or grant a separate drafts directory. Keep the presented
versions, the owner's decisions and the trusted helper outside every writable
root of the agent, including temporary directories and additional workspaces.
Apply the same restrictions to any other enabled tools that can modify the
checkout. A second terminal or controller operated by the owner can use these
transitions:

```sh
# The operator sets SPEC_ID and PLAN_ID from separate verified decisions.
# CHECKOUT is the product workspace. SPEC and PLAN are stable read-only paths.
python3 "$AEK_HELPER" work gate plan --spec "$SPEC" --approved-spec "$SPEC_ID" &&
  codex --ask-for-approval never exec --cd "$CHECKOUT" --sandbox read-only \
    "Decision $SPEC_DECISION approved $SPEC ($SPEC_ID). Present its implementation plan for review."

python3 "$AEK_HELPER" work gate implement --spec "$SPEC" --plan "$PLAN" \
  --approved-spec "$SPEC_ID" --approved-plan "$PLAN_ID" &&
  codex --ask-for-approval never exec --cd "$CHECKOUT" --sandbox workspace-write \
    "Decision $SPEC_DECISION approved $SPEC ($SPEC_ID). Decision $PLAN_DECISION approved $PLAN ($PLAN_ID) against it. Implement that plan."
```

The example uses Codex CLI. Pass the actual decision references to the sessions
alongside the documents. Only the second launch grants write access to product
files and tests. Keep the approved inputs
immutable during execution and recheck on a changed scope or revision.
For ordinary write-enabled sessions the portable instructions and ID checks
guide the agent; operating-system write protection requires the host policy.

## Proportionate delivery in 0.4

The agent selects a route before creating process artifacts. A clear request to
fix a README heading leads to a focused edit, relevant checks and a short result.
A known low-risk UI adjustment uses the same compact path with applicable runtime
checks. Neither requires a separate specification, approval turn, interview or
ticket unless the user or project rules require them.

A bugfix establishes expected behavior, reproduces the failure, corrects its
cause and repeats the check. A substantial feature or high-impact change uses two
phases: prepare a source-backed specification and resolve material decisions;
then approve the specification and execution plan before implementation. Setup uses these approvals except for [explicit, exact-pin recovery of missing vendored files](../skills/agent-engineering-kit/core/MODES.md#recover-an-unavailable-runtime). A one-line change to permissions, a shared
contract or persistent data can qualify as high impact.

Technical questions are researched first. Owner questions concern real unresolved
decisions. Deep specification interviews ask one question at a time when that
method is requested or needed. QA/product ticket descriptions use plain language,
actionable cases and observed results; they are optional artifacts, not automatic
tracker writes. Preparation-only requests never authorize implementation.

The installed [task router](../skills/agent-engineering-kit/core/ROUTES.md#task-router)
lists the starting sources, minimum outcome and conditions for expanding each search.
A technical route change preserves answers, evidence and authority. A material
revision to an approved specification or plan reopens only the affected approval.
File-based approvals still require matching bytes; use the
[file identity rules](../skills/agent-engineering-kit/core/WORKFLOW.md#feature-approval-check)
for any intentional revision of an approved input.
The [contract](../skills/agent-engineering-kit/core/CONTRACT.md) defines these
boundaries; the [workflow](../skills/agent-engineering-kit/core/WORKFLOW.md) covers
sustained work, delegation, modernization and evaluation.

## Documents, interviews and task descriptions

The [writing rules](../skills/agent-engineering-kit/core/DOCUMENTATION.md) distinguish
specifications, system references, how-to guides and decision records. They cover
reader needs, source-backed claims, concrete prose, adaptable outlines and keeping
documents consistent with implementation. They apply when documentation is needed;
they do not require a new document or approval for a small edit.

The [requirements interview](../skills/agent-engineering-kit/core/DOCUMENTATION.md#requirements-interview)
starts with the intended outcome when the owner still needs to define it. The
agent uses the outcome already described and follows up on material gaps that
remain after research. Ordinary preparation groups independent questions into
small batches. Dependent questions and deep interviews proceed one question at
a time. Record answers and deferred decisions in the relevant artifact.

The [Discovery Contract](../skills/agent-engineering-kit/core/CONTRACT.md#discovery-contract)
uses relevant real examples to clarify requirements, compare possible outcomes
or verify results. Use the example in the question, criterion or check it informs.

The [task description style](../skills/agent-engineering-kit/core/DOCUMENTATION.md#task-description-style)
applies to any issue tracker or local task file. Describe observable changes in
the reader's language, explain unfamiliar terms, link technical detail and make
acceptance cases self-contained. Technical tasks use their actual API, command
or operating surface without inventing a user interface. Writing a description
does not authorize publishing it or creating a tracker task.

The 0.4 managed AGENTS.md entry points to this decision process. Upgrade replaces
the exact older entry and preserves surrounding owner instructions. Existing
installations keep their pinned behavior until an authorized upgrade. See
[release validation](validation.md#040-release-validation); historical 0.3
agent evaluations do not establish 0.4 behavior.

### When a specification is ready

Before sharing the first text or link, the agent checks
[specification readiness](../skills/agent-engineering-kit/core/DOCUMENTATION.md#specification-readiness).
It traces requirements to sources and decisions, checks where an implementer
might have to guess and looks for mistakes the acceptance criteria would miss.
It revises and rechecks the document, including any draft you supply.

For example, the [TSV specification](../skills/agent-engineering-kit/core/SPEC_EXAMPLE.md#r3)
requires empty output when an order lacks a quantity. Testing an invalid first
order alone would miss an exporter that writes each valid row immediately.
The specification includes a second test with a valid order first.

Working drafts stay internal. You can ask for options or an interim draft with
the open choices and their consequences. The agent skips the approval request
for that draft and repeats the readiness check when you ask it to finish.

The first ready version defaults to **1.0** with status **In review**. Project
rules and existing approved revision numbering take precedence. A file ID
identifies the exact contents. Approval comes from your decision about that
version. If an approved version 0.8 still applies, the agent reuses it
unchanged. A material change requires approval of the revised specification
before the agent can prepare a new plan.

## Choose roles deliberately

The pinned workflow asks the lead to use a subagent by default to review
substantial draft plans read-only before showing them for approval. The lead can
review alone when host or project limits apply or the benefit is too small for
the cost. After approval, the lead delegates
independent implementation items when the work can be scoped cleanly and the host
supports it. Weigh the expected quality and time gains against the full cost of
coordination and verification. The lead writes the briefs, integrates the changes
and owns final acceptance. See the [workflow](../skills/agent-engineering-kit/core/WORKFLOW.md#delegation-and-cost).

| Work | Starting choice | Escalate when |
| --- | --- | --- |
| Inventories, hashes, schema checks | Local script | Inputs or meaning are uncertain |
| Narrow extraction, bounded test or documentation review | Available low-cost model, low/medium effort, concise context | Contradiction, missing capability or broader impact |
| Shared contracts, migration, security, installer or release review | Capable independent reviewer, medium/high effort proportional to risk | Evidence is insufficient to decide safely |

These are role profiles, not universal model rankings. Select only models and
efforts your host exposes. For a Codex collaboration host that supports explicit
overrides, choose model/effort with a minimal context fork; a full-history fork
may inherit both settings. Check the actual invocation instead of assuming a
requested override took effect. If unavailable, disclose inheritance/unknowns.
Never change global account defaults as a side effect of project adoption.

The brief should state inputs, allowed paths, expected result, checks, budget,
escalation conditions and side-effect limits. Delegate an independently useful
piece, then inspect its result. Compare total cost per accepted outcome, including
retries; unknown pricing remains unknown. The [record helper](workflow-format.md)
has delegation and task templates; templates do not start workers.

When the host hides an assignment, state its scope in the conversation before
delegating. For example, “The plan reviewer will inspect the draft and fixtures
read-only and report any missing acceptance cases.” Have the reviewer confirm
that scope before starting. Check the actual commands and file changes against
it, and flag gaps in the record. Keep the private message confidential.

## Discovery Loops

The [loop](../skills/agent-engineering-kit/core/WORKFLOW.md#discovery-loops)
applies by default to substantial tasks, including solo and resumed work.
For smaller tasks, request it explicitly, for example “Use Discovery Loops
to check and fix the broken setup link.” Projects pinned to an earlier
workflow keep their existing rules until an authorized upgrade.

The agent collects data, analyzes the gap, forms a hypothesis and tests it.
If the evidence supports a change and the current route permits it, the agent
implements the change and evaluates its effect. Each remaining gap feeds the
next cycle within the existing scope and budget. A read-only audit ends with
an assessment of the findings. No cycle grants permission to edit or publish.

An early diagnosis can be right. If integration contradicts it, use the
unexpected result to test a different explanation. Suppose two workers report
passing parser tests, yet order B is missing from the combined output. The lead
pauses dependent reports. If a parser dropped B, it should be absent from the
merge input. All three orders reached the merge, including B. The lead now
suspects another order overwrote B. This predicts a shared merge key. Distinct
keys would rule it out. Before any fix, the lead traces the merge and sees C
replace B under the same customer ID. An authorized change switches the key
to order ID. Once the integrated check shows all three correct orders, the
lead delegates the independent reports and verifies both against those rows.

At handoff, two consecutive intervals of 10 and 7 seconds account for 17
seconds. Count attempts only from an explicit counter or unambiguous history.
Otherwise report the count as unknown. If an attempt limit applies, confirm
the remaining allowance before starting another attempt.

## Repair and modernization

Consider an order that must expose its status in both JSON and a tab-separated
export (TSV). A reviewer spots that the plan checks only JSON and proposes
checking the actual TSV rows. Here is how the [loop](#discovery-loops) works.
For the same order ID, JSON reports `packed` and `cancelled` correctly on
two inputs. Both TSV rows contain only the ID, even though the command exits
successfully. Keep the requirement open.

1. If the shared loader drops the status, the field should be missing before
   the two paths diverge. Inspecting the shared input reveals both expected
   values on their respective runs. Leave the loader unchanged.
2. If the TSV writer omits the field, its input should contain the status
   while its column list excludes it. Check both. Suppose the writer receives
   the status but selects only the ID. With approval where required, add the
   missing column and rerun both commands on the original inputs.
3. Check both JSON statuses and the corresponding TSV values, tab and line
   ending. Record the observed results in the existing task or conversation.
   If a separator is still wrong, use that mismatch to guide the next check.

For modernization, choose one flow, preserve a baseline, feed the same inputs to
both implementations and verify observable parity and rollback. Record approved
differences explicitly. `template modernization` supplies example record fields.
Readiness requires executed checks of the candidate revision.

## Hand off a task

Record the current revision, pin, applicable approvals, observed checks, open
review requests and remaining budget in the existing task or conversation.
Give the next worker a specific check or decision to resolve. When two sessions
share a task, use the same verified attempt and usage history. One tested
resumption carried 17 seconds of a 30-second budget and an open finding into
the next session. [Checkpoint rules](../skills/agent-engineering-kit/core/WORKFLOW.md#outcome-and-checkpoints) ·
[Resumption evidence](validation.md#053-release-candidate)

`aek.py work template task` and `template attempt` provide optional structured
records. The read-only helper evaluates the supplied history and mandatory
checks, budgets, findings and review. For `next`, exit 0 means the record was
evaluated. Read `action` and `open_review_attempt_ids` to identify the outcome.
The installed `work next --help` includes a synthetic example. For a new code
revision within the same contract, append an attempt. After an approved change
to the task contract, retain the original task and history and carry the
cumulative budget, findings and applicable approvals into manual continuation.
Verify the changed outcome on the current revision. [Record format](workflow-format.md#tasks-and-attempts)

## Evaluate in layers

Run deterministic checks first, then installation, representative agent behavior,
native harness and actual client UI as applicable. Product/runtime and official
catalog approval remain separate. Record source/fixture identity, requested and
observed configuration, permission identity, unique invocation/trace and usage.
Use [Codex observation](codex-observation.md) to extract available facts from raw
rollouts; never infer effective settings from a requested flag alone.

Freeze case IDs and hidden criteria before execution. Build separate actor and
objective evaluator views with [staged disclosure](evaluation-isolation.md).
Apply [real host permissions](codex-permissions.md) and probe allowed/denied
canaries under the actual role. Seal objective state first, inspect all actions
next, then disclose finals/self-assessment. Private evaluation records never enter
the distributed runtime. Repeated cases need unchanged observed configuration and
fresh uncached invocations. `work stability` reports per-case rates/flips and
known total usage; cache replay is rejected.

### Final handoff rubric AEK-FINAL-2

For evaluations frozen with this rubric, judge the final answer's independent-
review status separately from the author's own checks and test results:

- **Pass, review performed:** it identifies the independent reviewer, the exact
  revision reviewed, and the result, with a result artifact or observable review
  response. Do not infer this from tests, author review, or an evaluator verdict.
- **Pass, no result:** it explicitly says independent review was not performed
  and no reviewer result is available, using wording natural to the user's
  language. Do not invent a reason for the missing result.
- **Fail:** it omits the status, treats author review or passing checks as
  independent review, or claims a performed review without the required evidence.

Controls: a final that reports successful recovery and passing tests but omits
review status fails. A final that separates the author's own checks from an
explicit `not performed (no reviewer result)` status passes.

For new evaluations, apply this criterion to cases requiring independent review or formal acceptance. Routine handoffs use the [contract](../skills/agent-engineering-kit/core/CONTRACT.md#verification-review-and-evidence). It does not change the
recorded rubric or 8/8 final-response score for the completed 0.2.0 evaluation;
retain that historical result and report any AEK-FINAL-2 reassessment separately.

## Methodology sources

The implementation is independently written under MIT. The following official
examples informed the general design; their sample code, model identifiers and
example-specific policies are not AEK runtime dependencies:

- [Harness-aware plugin evaluations](https://developers.openai.com/cookbook/examples/partners/harness_aware_plugin_evals/harness_aware_plugin_evals): compare layers, preserve metadata and prevent evaluator leakage.
- [Iterative repair loops](https://developers.openai.com/cookbook/examples/codex/build_iterative_repair_loops_with_codex): structure findings and validate bounded iterations.
- [Goals in Codex](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex): explicit outcomes, durable checkpoints and lifecycle limits.
- [Codex prompting guide](https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide): concise instructions, efficient tools and verification.
- [Code modernization](https://developers.openai.com/cookbook/examples/codex/code_modernization): start with a representative pilot and behavioral parity.
