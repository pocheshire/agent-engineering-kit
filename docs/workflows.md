# Working with AEK

## Select a workflow

These instructions describe **AEK 2.0.0**. Each project follows its installed
pin. See [upgrading from an earlier version](compatibility.md#upgrading-to-200)
for the changes to approvals and project instructions.

Describe the outcome in your own words. The agent first checks the
[rules of all projects involved](#before-the-first-search). It then traces
actual callers and checks what must stay compatible. A request for an
explanation or review ends with the findings.
A new edit follows the [decision rules](../skills/agent-engineering-kit/core/CONTRACT.md#workflow-for-changes).

| Goal | Optional Codex skill | First decision |
| --- | --- | --- |
| Prepare or revise a specification | `aek-spec` | Confirm the scenario before drafting. Stop at the requested document. |
| Implement a feature | `aek-feature` | Start at the first missing decision. Reuse an approved specification if it still applies. |
| Correct a typo | `aek-small-change` | Decide whether to simplify after the agent checks the wording, references and impact. |
| Fix a bug | `aek-bugfix` | Consider simplification only after the agent reproduces and isolates a local defect without edits. |

The four skills introduced in 0.5.0 use the same project pin as a request
in plain language. Selecting a skill grants no extra authority. For setup,
follow the [installation procedures](installation.md).

### Before the first search

In ordinary chat the agent handles permitted reads without asking you to
approve each one. The lead, workers and reviewers must each read the
[installed instructions](installation.md#reading-the-installed-instructions)
for **all known projects** before using product content from **any** of
them. Even a search with no matches, hashing code or reading a single line
of a guide counts. If a [linked source](installation.md#linked) is
restricted, the agent [asks you for read access](installation.md#reading-the-installed-instructions)
and waits for the path to become available.

The same rule applies before the agent assigns work. It can tell you
it plans to involve a reviewer after checking the rules. A review request
you can forward must wait. The reviewer could start immediately, and
another project's rules may limit what they can inspect.

On handoff or resumption each participant reads the rules again. If another
project comes into scope, the agent pauses dependent work, reads its rules
and rechecks the affected decisions. If it started too early, it reports
the mistake, finishes reading and verifies its conclusions again.

The agent checks [what each rule requires](../skills/agent-engineering-kit/core/CONTRACT.md#authority-and-trust)
for the action at hand. If both AEK and the project require the same
independent review, one review suffices. Extra local conditions still apply.
Decisions in `.aek/local.md` explain which permissions the agent needs.
The agent checks their sources and the actual approvals for your task.
If mandatory rules conflict, it shows you the consequences, recommends
a way forward and pauses the affected work for the owner's decision.

### Full workflow

1. **Confirm the scenario.** The [interview](#documents-interviews-and-task-descriptions)
   follows discovery even for a complete brief. Once you confirm the example
   and resolve material choices, the agent prepares a
   [reviewed specification](#when-a-specification-is-ready).
2. **Approve the specification.** To continue to a plan, approve the exact
   version shown. For a file, look for its path, version and full `spec_id`.
   The file check must return `ready_to_plan` before the agent can outline
   or assign the plan.
3. **Approve the plan separately.** Each stage delivers something you can
   accept on its own or resolves a material risk. For a file, the full
   `plan_id` binds the plan to the specification. After approval, the file
   check must return `ready_to_implement` before any work on implementation,
   including assignments.
4. **Review the result.** The agent checks each affected consumer and reports
   what passed, what remains open and whether to accept the patch. It gives
   a separate [release recommendation](../skills/agent-engineering-kit/core/CONTRACT.md#patch-handoff).

The project-pinned `aek.py work gate` compares file identities. The agent
checks the actual decisions in the conversation or task. Preserve presented
files unchanged, even for a checkbox. Record progress separately. The
[approval check](../skills/agent-engineering-kit/core/WORKFLOW.md#feature-approval-check)
also covers exact chat text and earlier decisions. If the expected result
changes, revisit the scenario. If only the method changes materially, seek
approval of a revised plan against the same approved specification.

### When a correction can be simpler

A spelling mistake in a heading can qualify. Renaming that same word in a
shared API requires the full workflow. So do new capabilities and changes to
permissions, payments or data safety. For a bug, the agent also shows the
existing requirement, failure and cause, and checks that other scenarios
keep their behavior. If reproducing it takes edits, use the full workflow.

Suppose you request the same correction in two projects. The second
requires a plan before any edit. The agent can ask both questions at once.

> In both guides, “Reciepts” appears only in the heading. I propose to
> change it to “Receipts”, compare the changed lines and check links.
>
> May I make just these two corrections without a separate AEK interview,
> specification and plan?
>
> Do you also approve the proposed change and checks as the second
> project's required plan?

If you [agree to simplify](../skills/agent-engineering-kit/core/CONTRACT.md#simplification-consent)
but leave the local plan pending, both edits wait. You can authorize the
first correction separately. The agent then changes only the first guide.
One clear reply can settle both decisions if the project permits it.
The agent keeps valid decisions and waits for missing ones before even a
temporary edit or an assignment to make the change.

If you decline simplification but still want the change, the agent starts
the interview. If the heading also names a field in an API response, the
agent pauses and shows how existing clients could lose that field. The
change now needs the full workflow.

### Strict control of product reads

Ordinary chat relies on the agent following the rules. For
[strict access control](../skills/agent-engineering-kit/core/ENTRY.md#strict-access-control),
the host must restrict each participant to instructions and necessary
metadata from the start of the session. This includes the initial context,
attachments, tools, connected services and child processes. Once the host
confirms a participant received the full rules and procedures for every
project, it can enable that participant's authorized reads. Others must
receive the rules themselves. Write access stays closed. The same
protection must cover each new project before any product access there.

| Environment | Limit of the available evidence |
| --- | --- |
| Codex CLI 0.169.0 on macOS | [Command profiles](validation.md#codex-app-server-command-profiles) restricted local commands and their child processes. A separate client request returned a file those commands could not open. Strict control across a live chat remains unverified. |
| Codex Desktop | The App Server checks did not cover the Desktop interface. Enforcement for each participant in the app remains unverified. |
| Claude Code | No live session was tested. Enforcement remains unverified. |

If the requested protection is missing, unverified or interrupted, the
agent stops, explains the gap and waits for verified protection or your
explicit choice to continue in ordinary chat. Project rules still apply.
If product content arrived before the rules, strict control requires a
fresh session.

### Enforcing the boundary in an execution host

To restrict **writes** during preparation, start the agent with a read-only
product checkout. This still exposes product content. The host can accept
drafts in chat or grant a separate drafts directory. Keep the presented
versions, the owner's decisions and the trusted helper outside every writable
root of the agent, including temporary directories and additional workspaces.
Apply the same restrictions to any other enabled tools that can modify the
checkout. The owner can run each Codex CLI launch separately from a trusted
terminal or controller.

In both sessions, `INTERVIEW_REF` points to the concrete scenario, the owner's
original confirmation and the material answers in the existing conversation
or task. Verify each approval before launching its session. `SPEC_DECISION`
and `PLAN_DECISION` refer to the separate approval messages. Use trusted
references the session can open within its permissions. Keep untrusted text
out of shell commands. File IDs identify exact revisions. They carry none of
these [decisions](../skills/agent-engineering-kit/core/WORKFLOW.md#outcome-and-checkpoints).

```sh
# CHECKOUT is the product workspace. SPEC and PLAN are stable read-only paths.
# Use the SPEC_ID shown with the specification the owner approved.
python3 "$AEK_HELPER" work gate plan --spec "$SPEC" --approved-spec "$SPEC_ID" &&
  codex --ask-for-approval never exec --cd "$CHECKOUT" --sandbox read-only \
    "Check the scenario confirmation and answers at $INTERVIEW_REF.
     Verify that $SPEC_DECISION approves $SPEC ($SPEC_ID).
     If these decisions still apply, present the implementation plan for review."
```

After the owner approves the plan for that specification, use the `PLAN_ID`
shown with that plan.

```sh
python3 "$AEK_HELPER" work gate implement --spec "$SPEC" --plan "$PLAN" \
  --approved-spec "$SPEC_ID" --approved-plan "$PLAN_ID" &&
  codex --ask-for-approval never exec --cd "$CHECKOUT" --sandbox workspace-write \
    "Check the scenario confirmation and answers at $INTERVIEW_REF.
     Verify that $SPEC_DECISION approves $SPEC ($SPEC_ID) and
     $PLAN_DECISION approves $PLAN ($PLAN_ID) for that specification.
     If these decisions still apply, implement the plan."
```

Only the second launch requests write access to product files and tests.
Keep the approved inputs immutable and recheck any change in scope or revision.
In ordinary write-enabled sessions, the instructions and ID checks guide
the agent. Operating-system write protection requires a host policy.

## Proportionate delivery in 0.4

**Historical note.** In 0.4, the managed `AGENTS.md` entry routed work
through the project's pin. That workflow let an agent make a bounded change
directly when project rules permitted it. See [0.4 validation](validation.md#040-release-validation) and the
[current workflow](#select-a-workflow).

## Documents, interviews and task descriptions

The [interview](../skills/agent-engineering-kit/core/DOCUMENTATION.md#specification-interview)
uses the outcome you described. The agent shows where the project matches
your expectations, where it differs and what a user would observe on one
concrete input. It compares alternatives on that same input. One reply can
resolve the choices and confirm the scenario. After a correction the agent
rechecks affected calls, failure and recovery, then asks you to confirm the
revised scenario. Switching tools or workers preserves applicable decisions.

A request to “write a draft” still includes the interview. If you explicitly
ask to compare options while a decision is open, the agent can show those
options and their consequences without requesting approval.

The [writing rules](../skills/agent-engineering-kit/core/DOCUMENTATION.md)
cover specifications, references, guides and decision records. A required
local format that conflicts with the template needs resolution before
writing. A chat-only request produces no file.

The [task description style](../skills/agent-engineering-kit/core/DOCUMENTATION.md#task-description-style)
applies to any issue tracker or local task file. Describe observable changes in
the reader's language, explain unfamiliar terms, link technical detail and make
acceptance cases self-contained. Technical tasks use their actual API, command
or operating surface without inventing a user interface. Writing a description
does not authorize publishing it or creating a tracker task.

### When a specification is ready

The seven sections of the [template](../skills/agent-engineering-kit/core/SPEC_TEMPLATE.md)
start with the goal and current behavior. Section 3 explains the whole
solution before the list of requirements. The agent checks
[readiness](../skills/agent-engineering-kit/core/DOCUMENTATION.md#specification-readiness)
before sharing any new or revised specification, including supplied drafts
and resumed work. It looks for plausible mistakes that the checks could miss.

In the [export interview](../skills/agent-engineering-kit/core/DOCUMENTATION.md#worked-interview),
one missing quantity rejects the whole batch. The [specification](../skills/agent-engineering-kit/core/SPEC_EXAMPLE.md)
tests an error on the last order to catch a writer that emits rows too early.
A valid batch in the order A102, A101, A103 catches sorting in either
direction. Both the specification and its [plan](../skills/agent-engineering-kit/core/WORKFLOW.md#worked-plan)
include the complete cases for the same revision. A reviewer can work
from either document.

The warehouse and delivery service both need the verified file. Either
can test it first. That order depends on which environment is available.
The owner approves one plan for all stages. If project rules require
the agent to invite you to supply extra examples, it does so and prepares
its own cases. If a particular set is required, the dependent work waits
for it.

The first ready version defaults to **1.0** with status **In review**. Project
rules and existing approved revision numbering take precedence. A file ID
identifies the exact contents. Approval comes from your decision about that
version. If an approved version 0.8 still applies, the agent reuses it
unchanged. Changed requirements need a revised, approved specification
before the agent can prepare a new plan.

## Review the result

Authors and reviewers [check the actual change](../skills/agent-engineering-kit/core/CONTRACT.md#verification-review-and-evidence)
against your request, project rules and agreements. What must change?
What must still work? Could existing behavior now cause a problem?
For each promise that can fail on its own, which observation would
expose that failure even if everything else worked?

In the [export example](../skills/agent-engineering-kit/core/SPEC_EXAMPLE.md#r4),
a receipt confirms arrival. If an adapter converts line endings, that
check still passes. To close the gap, compare the bytes at each
destination with the original export. A mismatch at the warehouse
would establish a defect. The reviewer would trace the cause and check
whether it also affects delivery or a safeguard prevents it there.
If a required source is incomplete, the reviewer asks for the missing
evidence before drawing a conclusion.

A brief update or answer to a narrow question about code or a document
can focus on what the agent checked. A review alone ends with findings.
During approved implementation the agent fixes omissions within scope
and rechecks the affected paths.

## Choose roles deliberately

The pinned workflow asks the lead to use a subagent by default to review
substantial draft plans read-only before showing them for approval. The lead can
review alone when host or project limits apply or the benefit is too small for
the cost. After approval, the lead delegates
independent implementation items when the work can be scoped cleanly and the host
supports it. Weigh the expected quality and time gains against the full cost of
coordination and verification. The lead writes the briefs, integrates the changes
and verifies the result. See the [workflow](../skills/agent-engineering-kit/core/WORKFLOW.md#delegation-and-cost).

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

The lead checks all findings against the current revision, including
those from self-review, other reviewers and earlier handoffs. A solo
agent does the same. A finding is material if it could change whether
the work meets an agreement, can be accepted or can be released. Pass
on the evidence for each open issue and what resolved each earlier
objection. A link to an accessible discussion or review suffices.

Start the overall answer with what affects the decision. Include every
open material finding. Say who is affected, when and how. Give the
evidence, any disagreement and the next check. For each material
objection you close, say briefly what disproved it or which check
confirmed the fix. If an authorized decision changed the scope, say
who made it and what it excludes. Never count an excluded check as passed.

When [delivering a patch](../skills/agent-engineering-kit/core/CONTRACT.md#patch-handoff),
state whether it is ready for acceptance. An open material finding within
that scope blocks acceptance. An optional improvement can wait. Give a
separate release recommendation under the project's rules.

In progress updates and at handoff, report only what the evidence already
shows. An agent that inspected only the local export can describe the
file. If you confirm receipt, the agent credits your report. Independent
verification requires a check at the receiving end. Distinguish failures
from checks never run. After a fix, repeat affected checks on the delivered
revision, including older ways of using the feature that must still work.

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
