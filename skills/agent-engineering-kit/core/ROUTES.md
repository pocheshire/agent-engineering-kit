# Development routes

## Task router

Apply the pinned [authority rules](CONTRACT.md#authority-and-trust) and scoped
project instructions before product files. Select by outcome and impact. Follow
the row's procedure and read the pertinent evidence. Expand along a dependency,
conflict or unresolved decision. Use [Discovery Loops](WORKFLOW.md#discovery-loops)
for substantial work, including resumption. Use the loop on other tasks when asked.

| Request | Read now | Expand when |
| --- | --- | --- |
| Question, analysis or review | Named object and evidence for a read-only answer | Sources disagree or a producer lies across a boundary |
| Editorial or bounded work with a known outcome | [Direct work](#direct-work-and-small-change), target and nearest check | An instruction, interface or consumer changes |
| Known defect | [Bugfix](WORKFLOW.md#bugfix-with-red-test), expected behavior and reproducer | The check passes unexpectedly or the symptom differs |
| Uncertain cause or boundary | [Diagnosis](#escalation-and-diagnosis), closest working and failing cases | The first divergence crosses a boundary |
| New user-facing capability or caller-facing entry point, public contract change, material product choice or high-impact work | [Feature preparation](WORKFLOW.md#feature-in-two-phases), [Discovery](CONTRACT.md#discovery-contract) and governing requirements | An unresolved choice changes observable results or acceptance |
| Substantial implementation with an accepted specification | Accepted specification and [approval gates](CONTRACT.md#two-phase-procedure) | Independent work, a material revision or a new affected path emerges |
| New or revised standalone specification or requirements interview | [Specification interview](DOCUMENTATION.md#specification-interview) and supplied sources | A material choice remains or a check misses a required outcome |
| Product or QA ticket | [Ticket](DOCUMENTATION.md#ticket-for-humans), request and intended reader | Reporting completed work needs the actual diff and checks |
| Review feedback | Finding, reviewed revision, governing rule and evidence | A confirmed fix calls for the applicable change route |

Before writing, confirm the expected result and relevant failure paths from
the actual entry point and governing requirements. On resumption, verify the
revision, answers and applicable approvals. Continue at the first pending stage.
After a requirements answer, check the affected paths and the specification
before sharing it. For features, check the [relevant gate](WORKFLOW.md#feature-approval-check)
before each transition. A [named skill](#named-skills) or platform workflow
carries the same route and approval state.

For every patch delivery, state acceptance readiness and a separate release
recommendation in the final reply. Follow the [patch handoff](CONTRACT.md#patch-handoff)
and use only the applicable release requirements.

## Named skills

| Selected skill | Route |
| --- | --- |
| `aek-spec` | [Specification interview](#specification-interview) and the standalone engineering specification. End with the document when the request is limited to it. |
| `aek-feature` | [Feature in two phases](#feature-in-two-phases). Use the prepare or execute row based on the requested outcome and the status of the specification. |
| `aek-small-change` | [Direct work and small change](#direct-work-and-small-change) when scope and impact fit that route. |
| `aek-bugfix` | [Bugfix with red test](#bugfix-with-red-test) for a known defect. Use [diagnosis](#escalation-and-diagnosis) when the cause or boundary is uncertain. |

The selected skill identifies a requested process. Confirm that the process fits
the actual task, governing instructions and available authority. For example,
a request for analysis stays read-only and a shared-contract change follows the
applicable two-phase route. Explain a material conflict and follow the route
the contract allows. The named entry alone grants no setup or write authority.

## Direct work and small change

Use for a clear, bounded outcome. Follow [change authority and impact](CONTRACT.md#workflow-for-changes)
for choices or changes to permissions, shared contracts, payments, persistence or navigation.

1. Locate the target and affected consumers. Check scoped rules and pending changes.
2. Make the focused edit within the current task and branch. A bounded request
   needs no standalone specification or plan unless the user or scoped rules require one.
3. Check what changed. A heading correction needs its diff and affected links.
   A behavioral adjustment needs the relevant test or runtime interaction.
4. Review the diff and report observed results and limits in the
   [patch handoff](CONTRACT.md#patch-handoff). For a QA handoff, give one to three
   self-contained cases when results are available.

Branch creation, commits, PRs, tracker writes and background QA require task authority.

## Escalation and diagnosis

Reassess when consumers expand, a shared contract or persistence boundary changes,
a new product decision is needed, or permissions, payment, migrations or
cross-component invariants are involved. Announce the reason and switch to the
appropriate existing route before dependent implementation. Carry forward valid
answers, approvals, branch, changes and evidence. A purely technical transition
within authorized scope does not itself require new permission. Material changes
to an approved specification or plan follow the contract's revision rules.
When a decision is missing, ask about the affected outcome and continue independent
work. An authorized route change needs no separate confirmation.

For diagnosis, state a hypothesis and an observation that distinguishes it from
alternatives. Trace the first divergence and compare working/failing cases. At a
material contradiction, verify the observation, revise the hypothesis and Impact,
and inspect analogous paths before another patch. For review feedback, validate
the finding against raw evidence, actual callers and the governing contract;
separate defects, suggestions and owner decisions.

## Feature in two phases

See [feature preparation and execution](WORKFLOW.md#feature-in-two-phases).

## Bugfix with red test

See the [bugfix procedure](WORKFLOW.md#bugfix-with-red-test).

## Specification interview

See the [specification interview](DOCUMENTATION.md#specification-interview).

### Requirements interview

See [requirements questions](DOCUMENTATION.md#requirements-interview).

## Ticket for humans

See [ticket preparation](DOCUMENTATION.md#ticket-for-humans).

### Task description style

See [task description style](DOCUMENTATION.md#task-description-style).
