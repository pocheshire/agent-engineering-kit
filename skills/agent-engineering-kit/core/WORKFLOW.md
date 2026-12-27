# Planning and bounded autonomous work

Read the [decision rules](CONTRACT.md#workflow-for-changes) for the next
action within the request. Start a new change with [discovery](CONTRACT.md#discovery-contract).
For a handoff or a resumed task first [recover the decision](#outcome-and-checkpoints).
Use the conversation or existing project records. Persistent notes require
write authority and applicable approvals.

## Feature approval check

Before drafting a plan or resuming implementation, find the owner's
confirmation of the **scenario** and the material answers. Then check
the applicable document approvals in order. One message can contain
distinct decisions about a scenario and an existing document.

If you have only “I approve this specification” and its ID, keep that
approval. Read the actual requirements and verify the relevant paths
before showing the concrete scenario. Ask for the missing confirmation
or answer. Wait before outlining, saving or assigning a plan, even if
`work gate` reports `ready_to_plan`. If the owner confirms the same
outcome, reuse the approval. A changed outcome requires a revision.

For each document decision, keep the artifact location, version or ID,
decision maker and message or record containing the decision.
The plan identifies its approved specification.
Reuse that evidence at handoff and on resumption. Keep the presented files
unchanged while they await a decision or serve as approved inputs. Record
decisions, checkbox updates and test results in the existing conversation, task
or handoff, outside those files. A separate file or automatic snapshot is not
required. A document's status describes its state at presentation; it may remain
in review after approval because the owner's original decision establishes the
current approval. Read-only discovery and checks of existing behavior can
continue while a decision is pending.

Any byte change, including a status, checkbox or whitespace correction, changes
the file identity. Note an incidental correction in the existing working record
without changing the approved input. When a revision is requested, preserve
the presented file, create a separate revision within authority and present
it through the same procedure.
Before the next dependent transition, obtain the decisions for the new IDs.
Changing the specification also changes the bound plan ID. Never transfer an
approval automatically to newly calculated IDs. For a new change to an ordinary
document use the [decision rules](CONTRACT.md#workflow-for-changes).

For new file-based documents, run the pinned `aek.py work gate` at presentation
and again before crossing the corresponding boundary. For a vendored install:

1. Run `python3 .aek/runtime/aek.py work gate plan --spec SPEC`.
   In the message requesting approval, show the file, its version and the full
   returned `spec_id`. Repeat this for a revision returned for changes. Keep
   the ID in the message so the presented file's bytes stay unchanged.
2. After approval, repeat with `--approved-spec SPEC_ID` using the ID from that
   presentation. Read the result before any plan action, including a chat
   outline, creating a draft file or assigning its author. Prepare the
   [execution plan](#execution-plan) only with both the decisions above
   and `ready_to_plan`. Checking an existing draft cannot establish this order.
3. Present the reviewed plan with the `plan_id` from
   `python3 .aek/runtime/aek.py work gate implement --spec SPEC --approved-spec SPEC_ID --plan PLAN`.
   This ID binds both files. Wait for the separate decision on that presentation.
4. Before implementing or assigning implementation, repeat step 3 with
   `--approved-plan PLAN_ID` from the approved plan presentation. Proceed only on `ready_to_implement`.

A pending check prints the identity to present and exits 1; invalid input exits
2. Exit 0 applies only to the requested transition. A linked install resolves
the same helper from its permitted pin. The checker reads files and compares
identities. Supply accepted IDs only from actual prior decisions: copying
freshly calculated IDs into approval arguments cannot establish approval.
An execution host can keep product paths read-only through preparation and
enable its writer only after verifying the decisions and the implementation
check. In an already writable checkout the host still controls filesystem access.

For a specification or plan shown in chat, or an applicable earlier approval
without IDs, identify the exact shown text or immutable revision in the decision
history and compare it with the scope being executed. Reuse it when unambiguous.
When a new file-based plan builds on an already approved chat specification,
use an authorized, exact copy of the shown specification. Verify its contents
against the original presentation and decision before associating its calculated
`spec_id` with that decision. The same comparison can bind an older approved
file revision to its ID. Record the evidence and present the new plan normally.
If an exact file copy is unavailable but the approved text is identifiable,
present the plan with a reference to that exact text and verify both decisions
in the conversation. A reconstruction from memory cannot establish identity.
If a decision, its subject, or the plan's link to the accepted specification
cannot be established, present the affected revision and wait. A newly drafted
document in the current turn cannot supply its own approval. After a material
change follow the [two-phase procedure](CONTRACT.md#two-phase-procedure).

## Execution plan

The specification settles the outcome. The current project tells you
which work can start. Before describing a dependency or drafting stages,
trace the implementation and check the condition that sets the order.
The same requirements can lead to a different plan when that condition
changes. If you cannot check it, make the dependency conditional.

**Where should the examples come from?** The specification can settle
what to test while the project still calls for input from someone else.
Check which material they supplied and what the local rule asks you to do.

- If a required set is inaccessible, explain what depends on it and ask
  for it in a permitted form, such as pasted text. Pause only the dependent
  work and use the examples when they arrive.
- If you must invite the owner to supply examples but the reply is optional,
  invite them while they can still contribute. Prepare complete cases from
  the approved requirements and continue without waiting.

Build **one plan in work order**. Start with the approved specification
revision, the intended result, its exceptions and a short explanation of
the approach. Separate technical dependencies from your choice of schedule.
Which work could start earlier with another maintainer? Which check still
needs a particular input or environment? Renumbering requirements leaves
those dependencies intact. See the [worked plan](#worked-plan).

Test each boundary. If the next stage never starts, what useful result
can the owner accept or which concrete uncertainty is now settled?
For [one correction with one outcome](#when-one-stage-is-enough), put the
reproducer, fix, regression checks and review in one stage. A failing test
can be its starting point and integrated verification its exit. Split off
a test or review only when it has an independent outcome. Keep unrelated leads from
[discovery](CONTRACT.md#discovery-contract) out of the critical path.

Give each stage a concrete title. Show its starting conditions, owner,
what to change and where, the observable check and what the result unlocks.
Keep changes with their checks. Identify requirement IDs, allowed writes
and safe parallel work beside the stages or in a small table afterwards.
For each proposed worker give the expected result, model and reasoning
effort. Report inherited, host-selected or unknown settings accurately.

Write each agreed scenario in full **once in the plan**, including exceptions,
failures and recovery. Place it with the relevant stage or point from the
stage to the case elsewhere in this plan. Give shared conditions once per
group. Before presentation, walk through each case on paper using only
the plan. Then compare inputs, permissions, steps and expected results with
the approved specification. Restore omissions, remove repeated descriptions
and check that the text and tables agree on prerequisites. A change to
the agreed outcome needs the
[revision procedure](CONTRACT.md#two-phase-procedure).

For substantial tasks, launch a read-only subagent by default after drafting
the plan and before presenting it for approval. Before assigning the review,
make its scope visible as described in [Discovery Loops](#discovery-loops).
Provide the draft, the approved specification and the review scope.
Ask the reviewer to map requirements to stages, walk through them in order
and check for missing work, ownership conflicts and unavailable inputs.
Identify a plausible wrong result that could pass every stage together,
including a failure of a previous consumer. Fix a confirmed gap so the
check distinguishes the incorrect result. Resolve material findings before
presenting the plan. After changes, have the reviewer recheck the affected
parts against the final revision. State which revision was reviewed.
Use a solo review for small tasks or when host limits, project rules, or the
expected benefit relative to cost make delegation a poor fit. For a substantial
task, state the reason when presenting a plan reviewed by the lead alone.

If the contract requires independent review of the implemented result, show who
will review it or identify the obstacle to arranging that review. Final
acceptance depends on the evidence required by the contract.

Before presenting the plan, [check the handoff](#outcome-and-checkpoints),
including what the project required you to discuss with the owner.
For a file, summarize the approach, boundaries and a decisive check in chat
with the [required identities](#feature-approval-check). Obtain one decision
on the whole plan. Track progress outside the presented file.

## When one stage is enough

A pickup order appears in the count but is missing from the list.
The owner confirmed that the latest method takes precedence, falling back
to the original. With the specification approved, one stage is enough.
The list maintainer reuses the count's selection rule in the filter and
checks both lists. A courier order switched to pickup appears only under
pickup. A second order with no override remains only under courier.
Checking just the pickup count would miss a duplicate.

## Worked plan

**Order export for two recipients.** After the
[interview](DOCUMENTATION.md#worked-interview), the owner separately
approved [specification 1.1](SPEC_EXAMPLE.md) and the planning check
passed. The operator needs a complete file of
tab-separated values (TSV) in input order for manual use. The warehouse
and delivery service need identical copies. A missing quantity must stop
TSV output before even the header appears. A header alone could pass
for an empty batch.
The scheduled job still needs its default comma-separated values (CSV).
Stored orders and spreadsheet imports stay outside this change.

**Approach.** Validate the batch once and send the same bytes through both
adapters. Rebuilding the rows could change line endings. After stage 1,
both adapter maintainers can work in parallel. Each checks what the shared
writer already supplies before changing the adapter. The warehouse test
environment is online and delivery is offline, so we can verify stage 2
first. If only delivery is available, verify stage 3 first.

| Stage and owner | Starting point and work | Check and usable result |
| --- | --- | --- |
| 1. Produce TSV · export maintainer | Start with the unchanged command and capture the CSV baselines. Update the format selector and validate the whole batch before the TSV writer starts. | Run R1–R3 below. A verified file is ready for manual use and both adapters. |
| 2. Connect warehouse · warehouse maintainer | After stage 1, connect the warehouse adapter to the verified export. | With warehouse access, run R4 below. Warehouse receipt can be accepted independently. |
| 3. Connect delivery · delivery maintainer | After stage 1, connect the delivery adapter to the verified export. | With delivery access, run R5 below. Delivery receipt can be accepted independently. |

The host chooses model and effort for each worker. An independent reviewer
reviews the draft plan without edits before presentation. Wait for plan
approval and the implementation check before assigning or starting work
on the change. Each maintainer may edit only the named component and its
tests. With one maintainer, do the same work in sequence. The lead and an
independent reviewer check the combined change before acceptance.

**Checks for the three stages**

**Inputs and access.** The operator needs permission to export test orders.
The reviewer needs read access to the command's implementation. Use these
order IDs and integer quantities in the order shown. The pair is
`A101 × 2`, `A102 × 5`. The triple is `A102 × 5`, `A101 × 2`, `A103 × 3`.
Capture standard output (`stdout`) and standard error (`stderr`) separately
and record the exit status.

**Default CSV · R2.** Before any edits, run `orders export` without options
on each valid batch. Save the original CSV bytes from stdout for each input.
After the change, repeat both runs. Each must match its own baseline byte
for byte. Expect status `0` on every run.

**Valid TSV · R1.** Run `orders export --format tsv` on each batch.
Expect status `0` and the exact UTF-8 bytes below. Each `\t` denotes one
tab and each `\n` one line feed (LF), including the final LF.

| Input | Exact stdout |
| --- | --- |
| Pair | `order_id\tquantity\nA101\t2\nA102\t5\n` |
| Triple | `order_id\tquantity\nA102\t5\nA101\t2\nA103\t3\n` |

**Missing quantity · R3.** Inspect the TSV path for validation of the
whole batch before the first write. Run `orders export --format tsv` five
times, leaving only the indicated quantity missing in each run.

1. A single order `A101` with no quantity.
2. The pair with the quantity missing from `A102`.
3. Three fresh copies of the triple, removing the quantity from `A102`,
   `A101` and `A103` in turn.

Each run must return status `2`, write zero bytes to stdout (no header)
and name the affected order ID and the missing quantity on stderr.

**Retry · R1.** In the last triple, restore the quantity of `A103` to `3`.
Rerun the TSV command. Expect the exact triple output above and status `0`.

**Receipt at each destination.** Use accounts allowed to send test files
and inspect them at the receiver. In each independent case, send the
verified TSV output for the triple through the indicated adapter. At the
destination, compare the received file byte for byte with that output
and obtain confirmation of receipt for the same file.

| Available test environment | Action | Acceptance |
| --- | --- | --- |
| Warehouse only · R4 | Send through the warehouse adapter. | Accept the warehouse after both checks. Delivery stays open. |
| Delivery only · R5 | Repeat through the delivery adapter. | Accept delivery after both checks. The warehouse stays open. |

After integration, export the triple again and verify its exact TSV output.
Repeat the file and receipt checks at both destinations. Recheck default
CSV for both batches against the original bytes.

## Discovery Loops

Use this loop for all substantial work, including solo and resumed tasks.
For other work use it only on explicit request. A required approval or a
subagent alone does not make a task substantial.

Stay within the selected route at every step. Reuse applicable approvals
across cycles. Follow the [revision rules](CONTRACT.md#two-phase-procedure)
when requirements or the plan change materially. Experimental edits to code,
executable tests, fixtures or configuration require the same authority and
approvals as implementation, even if temporary or delegated. For analysis,
audit or document-only requests, skip product implementation, evaluate the
requested result and state what remains unimplemented.

1. **Collect data.** Name the target outcome and its source. Establish the
   baseline at a known revision, including environment limits. Reuse valid
   evidence and gather only what is missing. Trace the actual path and
   check a working analogue against current project rules.
2. **Analyze.** Compare observations with the target. Separate assumptions
   from facts. Locate where behavior diverges or a new outcome becomes
   impossible. Check callers outside the obvious path. Choose a gap by
   impact and dependencies.
3. **Form a hypothesis.** Propose a cause or a change that could close the
   gap. Before checking, state a prediction and what would refute it in the
   conversation, assignment or check itself. For an integration discrepancy,
   explain the observed gap and the prediction together in chat as below.
4. **Test the hypothesis.** Run the smallest authorized check that separates
   the alternatives on the same input. Inspect the first divergent value
   and compare the observation with the prediction. If refuted,
   skip that change and return to step 1 with the new fact. Reconsider the
   explanation and affected paths. If inconclusive, identify the observation
   needed to decide and return to step 1 to seek it within scope. Avoid blind retries.
5. **Implement.** When the evidence supports a change and the route permits
   it, make the smallest change that addresses the tested hypothesis. For a
   [bugfix](#bugfix-with-red-test), reproduce the defect before the fix.
6. **Evaluate the result.** Compare the integrated revision with the baseline,
   prediction and acceptance criterion. Check affected paths for regressions.
   Report what changed and what remains. For effects observable only after
   release, distinguish local results from the missing observation and state
   how it affects acceptance.

During specification preparation, apply steps 5 and 6 to the working text
only after the [interview](DOCUMENTATION.md#specification-interview) permits drafting.
For example, if a list must preserve insertion order, a check with sorted
input would also pass if the list sorted every item alphabetically. Revise
the example to use out-of-order names and verify the expected sequence
against the requirement. Leave product files and tests unchanged.

Apply [delegation and cost](#delegation-and-cost) to independent work. Give
each worker a question or hypothesis and the evidence to return. If the brief
is hidden or its visibility uncertain, **before delegating** share a safe
summary in the chat or another authorized record visible to the reviewer.
Include the role, task, read-only or permitted edit scope and expected check.
Omit secrets, label it a summary and update it before changing the assignment.
Ask workers to confirm scope visibly before starting and return observations,
method, revision and limits. Compare actual actions with the agreed scope.

**Integration discrepancies.** The lead may inspect inputs and suggest causes
early. If the supplied evidence already shows a discrepancy, use it. Otherwise
first gather enough data to establish the difference. **Before running or
delegating a diagnostic check**, the lead briefly states in the existing chat
what was expected, what actually happened and how that specific difference
points to a possible cause. Predict the specific effect the check should
reveal and what would rule it out. Test the prediction before
correcting anything. Hold dependent work until the lead checks the raw evidence
and verifies the integrated result.

> The display shows 68 °C instead of 20 °C. The higher value matches a
> conversion to Fahrenheit. If the converter used the wrong unit, it will
> return 68 °F. A return value of 20 °C would rule that out.

Apply the [stopping conditions](#review--repair--validate) throughout. If the
baseline already satisfies all completion criteria, finish without a change.
When access or an owner decision blocks one path, identify what would unblock
it and continue independent authorized work within budget. While work can
proceed, take any remaining gap, regression or newly available work back to
step 1 and reassess assignments. Explain which observation led to that choice.

In the existing conversation or [checkpoint](#outcome-and-checkpoints),
connect the fact, prediction, test result, change or reason to skip it,
assessment and next decision. On handoff or resumption recheck the revision
and carry forward negative results, open questions, approvals and cumulative
team usage. Changing the hypothesis, worker or session never resets limits.

Use a reliable explicit attempt count or an unambiguous history. Without
either, mark attempts used and remaining as unknown. Never infer them from
time intervals, steps or workers. Under an attempt cap, verify that attempts
remain before starting another. Honor established stop conditions and finish
without another cycle when completion is already verified.

**Example checkpoint**

> At r3 the export lacks status. A loader fault would leave the field empty
> before export. The input row contains `paid`, so we left the loader unchanged.
> The export still fails. Next check which fields the writer selects.

## Outcome and checkpoints

For any handoff, even a short fix, provide the goal, permitted actions,
project rules and revision, verified state and next check. Carry the
original [proposal and consent](CONTRACT.md#simplification-consent)
or the confirmed scenario, answers and applicable document decisions.
A summary such as “simple fix” cannot authorize a write. Follow the
[entry order](ENTRY.md) again across all projects before any product
read. Match each answer to the proposed action and its scope. Keep
outstanding local decisions with the joint request unless the owner
explicitly separated the work. If conditions match, continue at the
first unfinished step. Ask only for missing decisions. Reconfirm a
changed scenario after investigation.
Use the [revision rules](CONTRACT.md#two-phase-procedure) for material changes.

**At the start of a stage or on handoff**, recover what you owe from
the applicable rules, the conversation and the accepted documents.
Include constraints on how the work is done and any exceptions.
Read the relevant passages yourself. A summary can omit a condition
that changes the result. Check which work a shared change already
covers before editing a second consumer.

**Before handing over a document or code**, check each obligation
where you can see whether it was met. Use the text or diff and the
[evidence on this revision](CONTRACT.md#verification-review-and-evidence)
for the result. For required interactions check the conversation.
A reviewer can verify a complete plan without knowing whether the owner
had the chance to contribute.

Pass on the evidence for open findings, any unresolved disagreement and
what resolved earlier material objections. An accessible link to the
discussion or review suffices. A new lead should be able to explain
why a finding was closed. If required evidence is missing, repeat the
check within scope or request the evidence and leave the question open.
Recheck affected earlier paths after integration. Keep progress in the
current conversation or task, outside presented documents.

Before a long task, record the outcome, authoritative requirements, invariants,
mandatory check IDs, environment/commands, read/write/publication scopes, review
requirement and bounded attempt/time budget. Use a token cap only when usage is
observable. Unknown usage cannot establish compliance with a token cap. Budgets
bound delegated work too; they do not grant resources or extend authority.
Leave the checkpoint in the existing task, handoff or conversation. Give the
next worker the goal, current code revision and exact project pin. Include
the versions and identities of approved inputs with references to the decisions,
the permitted paths and actions, and the owners of work still in progress.
Record mandatory check IDs, observed results and evidence references, open
findings, review requests and the independent review for the delivered revision
when available. Include the remaining delta and the next check or owner decision.
On receipt, compare the live revision, pin and approvals with the checkpoint
before resuming dependent work.

Record attempts separately from time as described in [Discovery Loops](#discovery-loops).
Combine verified usage from lead and delegated work once. Preserve failures and
open requests when another worker continues. Keep unknown values visible and
confirm the remaining allowance before any capped retry.

`work next` supports one unchanged JSON task object per history. Its canonical
digest includes additional fields but ignores JSON whitespace and key order.
Use `attempt.revision` for a new code revision under the same task contract.
If an approved requirements change needs a different task object, keep the old
task and history unchanged and continue manually in the existing task, handoff
or conversation. Record the changed requirement, its decision, the switch to
manual checking and references to the original records. No new record format
or archive file is required.

Carry forward all attempts and usage, original limits, open findings and review
requests, remaining checks and applicable approvals. Add later observations to
those totals and preserve unknown values. Do not rewrite old digests or present a fresh chain as
the full history of the continuing work. Stop when seconds are unknown, or tokens
are unknown under an explicit token cap: the remaining budget cannot be confirmed.
Unknown cost without a cost limit does not itself block work. A requirements
change does not increase a budget or remove the [stopping conditions](#review--repair--validate).
Check the revised outcome at its current revision: an old `complete`, test result
or review does not establish completion of the changed scope.

Native Goals are an optional host facility. Create one only on an explicit user
request supported by the host. Goals do not replace project rules or evidence,
and their budget exhaustion is not task completion. Follow the host's lifecycle
and stop rules; never emulate an unlimited background service.

## Review → Repair → Validate

1. Review actual state and actions, identify findings with stable IDs, severity,
   violated invariant, evidence and the smallest remaining delta.
2. Reassess ownership of the remaining work under [Delegation and cost](#delegation-and-cost)
   before starting repairs. Repair the supported cause within authority.
   Reopen Discovery when a material contradiction invalidates the hypothesis.
3. Validate mandatory cases and indirect consumers at the current revision.
   Revisit each affected finding. Record the observation that confirmed a
   fix or refuted the concern. If scope changed, retain the authorized
   decision and exclude dropped checks from passes.
   Bind evidence and any independent reviewer result to that revision. Update the
   checkpoint with actual failed and successful usage.

Stop when the accepted outcome and every mandatory check are verified with no
unresolved material finding and required independent review is present. Stop
without declaring completion on budget exhaustion, unchanged failure fingerprints
without progress, missing authority or an unresolved owner choice. Report the
remaining delta and specific next decision. Use the [patch handoff](CONTRACT.md#patch-handoff)
for the acceptance verdict and remaining release checks. A structural record validator cannot
authenticate a command, a reviewer or a model's claim; inspect raw observations.
The offline `aek.py work` helper emits templates, validates records, derives a
conservative next action and aggregates repeated runs. It never executes commands
or starts agents. `work template task` is a synthetic example, not a grant or a
successful result. Use `work next --help` for the record interface, limits and a
self-contained synthetic example when using this optional helper.

## Delegation and cost

Choose roles to improve quality and shorten time to an accepted result while
minimizing total cost. Account for context transfer, coordination, verification
and likely retries. Use deterministic scripts for mechanical inventories, hashes
and format checks.

For substantial tasks, delegate ready, independent items to subagents by
default when the host supports it and their scope and checks are clear.
Respect the current route and obtain any required plan approval before
assigning implementation. After each integration, on review feedback, and
when resuming, check which remaining items or repairs are now ready. When
several can proceed independently and worker capacity and cost allow,
give each its own subagent assignment before starting local edits. Reuse an
available worker when its context helps. The lead checks the combined result.
Continue under the existing approval while the work stays within scope.
Keep dependent or overlapping edits with the lead when they need a single
owner. Host limits and disproportionate coordination costs can also justify
solo work. When keeping a ready item for local implementation, briefly record
the specific dependency, limit, or cost that motivated that decision.

The lead owns the technical decisions, integration, and quality of the final
result. When using [Discovery Loops](#discovery-loops), make assignment
boundaries and any prediction about an integration discrepancy visible in
advance. Give each subagent a precise brief covering the specific review or
edits, input locations, authorized read/write scope, expected result, acceptance
checks, budget, model and effort, and when to stop or escalate. For implementation,
include the approved specification and plan versions when the route requires
them. The lead inspects the actual changes, resolves conflicts, and verifies the
integrated result against the approved proposal or specification, as applicable.

Before assigning product work, finish the [entry steps](ENTRY.md) for all
known projects. Give each implementer and reviewer the roots, permitted
scope, applicable decisions and the same resolved reference and revision
for every rule set, including separately attached packages. Each worker
must obtain the rules and selected procedures for **all** projects before
their first product read. The lead's summary cannot supply those texts.
Start from each project's `.aek/ENTRY.md`. In the kit source tree without
an installed pointer, start with ENTRY and Authority and trust.
If an applicable package or rule changes during the task, reread it and check
its effect on scope and approvals. Give affected workers the updated references
and the resulting instructions before they resume dependent work. Reuse existing
approvals when the change stays within their terms.

Share only necessary context; do not silently inherit an expensive parent profile.
Select among capabilities the host actually exposes. Use a lower
cost model with low/medium effort for narrow extraction and routine checks; use
a stronger reviewer proportionate to shared contracts, security or release risk.
Do not use a weaker review merely to meet a price target. If the host cannot
select a model/effort, report the inherited/unknown setting rather than claiming
a cheap profile. Keep roles independent of the implementation author where
independent review is required. An actual reviewer result is mandatory evidence.

A reviewer can finish running checks and still be weighing a finding.
Before reporting their verdict, confirm you received it for this revision.
If you have only the check results, report those and leave the review open.

Compare total tokens, elapsed time, tool calls, known price and cost per accepted
outcome, including failures and retries. A smaller model can cost more overall.
Do not estimate unknown usage/prices or promote one provider/model as universal.

## Layered behavioral evaluation

Before starting test chats, tell the user which acceptance question needs fresh
evidence. Estimate the number of runs and total input and output tokens, including
child agents. Use a range based on comparable runs when usage is uncertain.
Reuse applicable evidence and start with the smallest sample that can answer the
question. Stop when it does. If more cases, hosts, repeats or retries are needed,
or the work would exceed the estimate, show the remaining gap, the additional
runs and their estimated tokens. Wait for the user's explicit approval to expand.

Separate deterministic checks, installation, standalone behavior, native agent
harness, representative client UI, product runtime and catalog publication.
Use the same frozen case IDs/inputs/graders across relevant layers; record where
the environment requires differences. Native CLI success does not prove desktop
UI activation. Capture requested and actually observed model/effort, harness and
version, entrypoint, available tools, permission identity, source/fixture/trace
hashes, invocation ID, cache mode and usage. Requested settings alone are not
observations. Unknown or mixed settings cannot establish comparable repeats.

Freeze hidden criteria outside actor-readable roots. Do not pass criteria or
earlier scores to the performer. An independent evaluator first inspects objective
code/state/tests and trusted original requirements without any generated narrator
files (including local.md, project.json, reports, changed Markdown or finals).
Seal that verdict, then disclose all actions, then author assessment/final replies.
Use explicit file allowlists, immutable hashes, separate host-enforced read roots
and an actual negative read canary. Prompt instructions or staged copies alone
do not prove isolation. Trusted harness receipts bind stages; digests are integrity
checks, not authenticated provenance. Keep private evidence outside distributions.

For stability claims, repeat critical cases within the agreed sample. Use unchanged effective
configuration, package and fixtures and uncached independent invocations. Report per-case pass rates, flips and whether
every repeat passed, plus total known cost. A cached replay, duplicate trace or
different configuration is not a stability repeat. Preserve failed rounds and
do not weaken frozen criteria after observing results.

## Bounded modernization

Start with one representative business flow, not a repository-wide rewrite.
Inventory its consumers, data/API contracts, environment and rollback path.
Capture a working baseline and characterization checks, then define the target
contract. Feed identical frozen inputs to baseline/candidate and compare output,
errors, persistence and relevant performance boundaries. Existing defects are
not silently normalized: record owner-approved differences separately. Check
parity with executed assertions; draft modules, placeholder tests and checklists
do not establish runtime readiness. Review the pilot and verify rollback before
expanding the pattern. Use existing feature/diagnosis routes and project planning
artifacts; no extra skill or compulsory orchestrator is needed.

## Feature in two phases

Whether called by name or in ordinary language, follow the
[two-phase procedure](CONTRACT.md#two-phase-procedure). Start at the first
unresolved decision in the requested work. Use [Discovery Loops](#discovery-loops)
for substantial tasks, including resumption.

**Prepare.** Follow the [discovery contract](CONTRACT.md#discovery-contract).
Compare the owner's description with actual callers, designs, failures and
recovery. Hold the [specification interview](DOCUMENTATION.md#specification-interview)
before any draft, even if the request supplies every answer. A supplied
draft can be inspected before confirmation. Apply [specification readiness](DOCUMENTATION.md#specification-readiness)
to the first handoff of every new or revised document. If only a specification
was requested, end there.

**Plan and execute.** Use the [approval check](#feature-approval-check)
before preparing or assigning the [execution plan](#execution-plan), and
again before acting on the approved plan. For each stage
[recover the obligations and check the result](#outcome-and-checkpoints).
If an external check is blocked, verify the local output and proceed with
independent stages. Keep the external check open. Recheck the most
vulnerable existing guarantee at its actual consumer. Use the
[patch handoff](CONTRACT.md#patch-handoff) in the final reply and any
delivery record.

## Bugfix with red test

1. Locate the existing requirement and every material caller. Inspect the
   actual implementation before reporting a cause, even in a progress update.
   Label unverified explanations as hypotheses. Compare working and failing
   inputs. Use [diagnosis](ROUTES.md#escalation-and-diagnosis) to isolate the
   first wrong value. An example in this guide is never project evidence.
2. Run an existing reproducer without edits. If automation is unsuitable,
   observe the same path on the actual platform and state why. A build
   failure, unrelated crash or unreachable assertion cannot establish the
   defect. For an unexpected pass, inspect the test ID, fixture, environment,
   path and assertion.
3. Check [eligibility](CONTRACT.md#simplification-consent) before proposing a
   fix. Compare the same input across callers. Different required results
   mean the [full procedure](CONTRACT.md#two-phase-procedure), even for a
   caller-only patch. If the cause is unknown, investigate further. For an
   eligible local fix, **wait for consent before editing or assigning it**.
   Use the full procedure if reproduction needs edits.
   When a run stops early, say where. In the [interview](DOCUMENTATION.md#specification-interview),
   use a specific input from the blocked case. Ask the owner to confirm
   the expected output and what must survive the fix. For example, “The
   import stopped before parsing. When importing product code `007`,
   should the catalog show `007` with both zeros intact?” Keep the
   proposed repair separate from this behavior. Never claim an unobserved failure.

   > The countdown test shows −3 minutes for an overdue task. The guide
   > requires zero. The formatter displays the raw difference and only
   > this label uses it. I'll clamp negative minutes to zero there, rerun
   > the test and check tasks due now and later. May I make only this
   > correction without a separate interview, specification and plan?

4. After the applicable decisions, correct the cause within scope. Rerun
   the same reproducer, project checks and boundary cases. Distinguish
   pre-existing failures. Review the diff and give a
   [patch handoff](CONTRACT.md#patch-handoff) with observed results, limits,
   acceptance readiness and an explicit recommendation to release or hold.
   Check that the recommendation names a reason grounded in this project.
