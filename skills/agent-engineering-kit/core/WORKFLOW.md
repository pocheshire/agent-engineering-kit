# Planning and bounded autonomous work

Use the execution plan for the two-phase routes under [CONTRACT.md](CONTRACT.md).
Direct work and small changes need only a brief action/check summary when useful.
Read the section for the event in the [Discovery contract](CONTRACT.md#discovery-contract).
Reuse the conversation or existing project artifacts for checkpoints. Persistent
records need write authority and applicable approval.

## Feature approval check

For a two-phase feature, identify the two owner decisions in order. For each,
keep the artifact location, version or ID, the decision maker and the message
or record containing the decision. The plan identifies its approved specification.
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
without changing the approved input. When a revision is requested, edit within
authority and present it through the same procedure; the path may stay the same.
Before the next dependent transition, obtain the decisions for the new IDs.
Changing the specification also changes the bound plan ID. Never transfer an
approval automatically to newly calculated IDs. Ordinary corrections to documents
outside an active presentation or approval remain ordinary document edits.

For new file-based documents, run the pinned `aek.py work gate` at presentation
and again before crossing the corresponding boundary. For a vendored install:

1. Run `python3 .aek/runtime/aek.py work gate plan --spec SPEC`.
   In the message requesting approval, show the file, its version and the full
   returned `spec_id`. Repeat this for a revision returned for changes. Keep
   the ID in the message so the presented file's bytes stay unchanged.
2. After approval, repeat with `--approved-spec SPEC_ID` using the ID from that
   presentation. Read the result before any plan action, including a chat
   outline, creating a draft file or assigning its author. On `ready_to_plan`,
   begin drafting. If the check is pending or fails, resolve it first. A check
   performed on an existing draft cannot establish this order.
3. Present the reviewed plan with the `plan_id` from
   `python3 .aek/runtime/aek.py work gate implement --spec SPEC --approved-spec SPEC_ID --plan PLAN`.
   This ID binds both files. Wait for the separate decision on that presentation.
4. Before implementation or delegation, repeat step 3 with `--approved-plan PLAN_ID`
   from the approved plan presentation. Proceed only on `ready_to_implement`.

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

Use a compact table or similarly scannable layout. Refer to the approved
specification version. Show work items, owners, dependencies, what can run in
parallel, and how each result will be checked. Add a small diagram if it helps
explain dependencies. For each proposed worker, show their task, allowed scope,
expected result, model, and reasoning effort. Where model or effort is inherited,
host-selected, or unknown, report that accurately.

For substantial tasks, launch a read-only subagent by default after drafting
the plan and before presenting it for approval. Before assigning the review,
make its scope visible as described in [Discovery Loops](#discovery-loops).
Provide the draft, the approved specification and the review scope.
Ask the reviewer to check for missing work, dependency and ownership conflicts,
risks, and gaps in verification. Ask them to
map requirements to plan items and identify an incorrect implementation that
could pass the proposed checks. Fix a confirmed gap so the check distinguishes
the incorrect result. Get the review result and resolve material findings before
presenting the plan.
Use a solo review for small tasks or when host limits, project rules, or the
expected benefit relative to cost make delegation a poor fit. For a substantial
task, state the reason when presenting a plan reviewed by the lead alone.

If the contract requires independent review of the implemented result, show who
will review it or identify the obstacle to arranging that review. Final
acceptance depends on the evidence required by the contract.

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
   evidence and gather only what is missing.
2. **Analyze.** Compare observations with the target. Separate assumptions
   from facts. Choose a gap and explain its priority by impact and dependencies.
3. **Form a hypothesis.** Propose a cause or a change that could close the
   gap. Before checking, state a prediction and what would refute it in the
   conversation, assignment or check itself. For an integration discrepancy,
   explain the observed gap and the prediction together in chat as below.
4. **Test the hypothesis.** Run the smallest authorized check that separates
   the alternatives. Compare the observation with the prediction. If refuted,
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

During specification preparation, apply steps 5 and 6 to the working text.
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
integrated result against the specification.

Provide the project root and resolved paths to the applicable AEK entry and
contract, using the pinned runtime for installed project work. Instruct the
subagent to use its first tool call to read only the pinned entry and CONTRACT's
Authority and trust section. Before product sources, apply scoped project rules
and local adaptations and read the applicable route and any required gates.
Provide the applicable decisions, approvals and checking scope in the brief.
Give each implementer and reviewer the same resolved reference and pinned revision
for every applicable rule set, including separately attached project packages.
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

Apply the same route for a plain-language request and for a named feature entry.
Choose the phase from the requested outcome and the state of the specification.
Use [Discovery Loops](#discovery-loops) for substantial work or on request
in either phase, including when resuming an approved plan.

**Prepare:** apply the [Discovery Contract](CONTRACT.md#discovery-contract).
Compare requirements with current code and designs. Identify conflicts, missing
states, errors and unfinished user journeys. When a real example helps verify
the result, name its specific source in the relevant acceptance criterion or check.
Resolve technical facts from sources. Use the
[requirements interview](DOCUMENTATION.md#requirements-interview) when the
intended outcome is missing or has material gaps. Reuse the owner's description
and settle material choices with the owner or under their delegation before
the first draft. Include success metrics when supplied or required. Keep an
architectural decision record when a significant choice warrants one.

Use the [engineering specification procedure](DOCUMENTATION.md#engineering-specification)
for new and supplied drafts. Before the first handoff of each revision, check
[specification readiness](DOCUMENTATION.md#specification-readiness), including
after an answer or on resumption. Look for an incorrect implementation that
would pass the criteria. Close any gaps and recheck before presenting the
specification for approval. Only an explicit request for an interim draft
or options permits sharing unresolved choices in a draft without approval.
A request only for the specification ends with the document, even if an
accepted version exists.

**Execute:** when implementation is requested, confirm the applicable specification
through the [feature approval check](#feature-approval-check) before drafting
or assigning the plan. Reuse existing approvals. Follow
the [execution plan](#execution-plan) procedure and present the plan for separate
approval before changing product behavior or delegating implementation. Then
implement in coherent steps with dependencies and checks. When resuming
[Discovery Loops](#discovery-loops), use any integration gap in the handoff
to explain the next prediction before testing it. Review the integrated result
against the approved scenarios and their requirement IDs. End with the
[patch handoff](CONTRACT.md#patch-handoff) in the final reply and in any
delivery record, including the independent review of the delivered revision
when required. Use existing task authority for any commit, PR or publication.

## Bugfix with red test

1. Establish expected behavior from authoritative requirements and inspect
   existing fixes or triage evidence. Reuse a valid reproducer when available.
2. Trace the symptom to a causal hypothesis. Use [systematic diagnosis](ROUTES.md#escalation-and-diagnosis) when cause,
   timing or affected boundaries remain uncertain.
3. Before changing product behavior, run the smallest reproducer asserting the
   correct outcome. A compilation error, unrelated crash or test that never
   reaches the affected path is not red evidence. For an unexpectedly green test,
   inspect the executed ID, fixture, environment, reached path and assertion.
4. If an automated test is unsuitable, record the reason and an observed runtime
   scenario using the real platform (browser, API, isolated database, simulator
   or device). Do not restructure production code solely to manufacture a test.
   If reproduction is unavailable, state the gap and strongest observation;
   do not claim a confirmed cause or red/green that was not observed.
5. Make the minimal supported correction. A bounded known fix needs no separate
   specification or plan approval. High-impact fixes use the contract's two-phase
   procedure before implementation; reproduction and diagnosis may proceed within
   existing authority. Product ambiguity returns to preparation.
6. Repeat the same reproducer, relevant regression cases and applicable build or
   type checks. Distinguish pre-existing unrelated failures. Review the diff and
   record passed, failed and unverified cases. Keep unrelated fixes separate.
   Finish with the [patch handoff](CONTRACT.md#patch-handoff).
