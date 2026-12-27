# Development routes

## Task router

First finish the [pinned entry](ENTRY.md), [Authority and trust](CONTRACT.md#authority-and-trust)
and local rules in **all** projects. A listing or hash cannot tell you what
they require. Use this table to choose what to read for the requested result.
Read the [decision rules](CONTRACT.md#workflow-for-changes), the selected
procedure and [discovery guidance](CONTRACT.md#discovery-contract) before
the first product request. For substantial work, including resumption,
use [Discovery Loops](WORKFLOW.md#discovery-loops).

Start with read-only discovery. Check the impact in each project before
choosing or promising a fix. Until then, describe what you will investigate.
The full procedure is the default. Even a one-line correction needs explicit
consent to simplify.

| Request | Read now | Expand when |
| --- | --- | --- |
| Question or analysis | [Evidence and conflicting claims](CONTRACT.md#authority-and-trust), then [how to investigate](CONTRACT.md#proceed--investigate--ask) | Sources disagree or a producer lies across a boundary |
| Review | [Check the result and the evidence](CONTRACT.md#verification-review-and-evidence) against the applicable rules and agreements. Report gaps without edits. | [Investigate](CONTRACT.md#proceed--investigate--ask) when a check could miss a broken promise |
| Local wording correction | [Check eligibility and ask](#direct-work-and-small-change) | A change of meaning, shared key or new behavior requires the full procedure |
| Known defect | [Reproduce and diagnose](WORKFLOW.md#bugfix-with-red-test) without edits | A different symptom or unclear cause needs more evidence |
| Uncertain cause or boundary | [Diagnosis](#escalation-and-diagnosis), closest working and failing cases | The first divergence crosses a boundary |
| Other change, material decision or declined shortcut | [Full procedure](CONTRACT.md#two-phase-procedure) and [feature preparation](WORKFLOW.md#feature-in-two-phases) | Check missing states, errors and indirect consumers |
| Accepted specification or existing plan | [Check the original scenario confirmation, answers and document decisions](WORKFLOW.md#feature-approval-check) | An approval is present but an earlier decision is missing, or an input, outcome or method has changed |
| Standalone specification or requirements interview | [Specification interview](DOCUMENTATION.md#specification-interview) even when requirements look complete | A material decision or confirmation is still missing |
| Product or QA ticket | [Ticket](DOCUMENTATION.md#ticket-for-humans), intended reader and actual evidence | Reporting completed work needs the diff and checks |
| Review feedback | [Check the finding](CONTRACT.md#verification-review-and-evidence) against the reviewed revision, governing rule and evidence | Work outside the agreed result is a new request to assess |

Use the same [review guidance](CONTRACT.md#verification-review-and-evidence)
when checking your own work or combining findings for the owner.

When a new consumer appears, inspect its contract and actual use before
describing the dependency. Keep the effect you observed separate from
what would happen after the change. Before an edit or assignment, verify
that the observed impact still fits.
On resumption, [recover the decision and remaining work](WORKFLOW.md#outcome-and-checkpoints).
A [named skill](#named-skills) or another platform carries the same limits.
A request for a document stops there. An analysis request stays read-only.

For every patch delivery, read [Patch handoff](CONTRACT.md#patch-handoff)
in `CONTRACT.md`. In the final reply state acceptance readiness, then
recommend release or a hold with the reason. Use only the applicable
release requirements.

## Named skills

| Selected skill | Route |
| --- | --- |
| `aek-spec` | [Specification interview](#specification-interview) and the standalone engineering specification. End with the document when the request is limited to it. |
| `aek-feature` | [Feature in two phases](#feature-in-two-phases). Use the prepare or execute row based on the requested outcome and the status of the specification. |
| `aek-small-change` | [Direct work and small change](#direct-work-and-small-change) to assess a possible local correction and request consent. |
| `aek-bugfix` | [Bugfix with red test](#bugfix-with-red-test) for a known defect. Use [diagnosis](#escalation-and-diagnosis) when the cause or boundary is uncertain. |

The selected skill identifies a requested process. Confirm that the process fits
the actual task, governing instructions and available authority. For example,
a request for analysis stays read-only and a shared-contract change follows the
applicable two-phase route. Explain a material conflict and follow the route
the contract allows. The named entry alone grants no setup or write authority.

## Direct work and small change

Locate the exact target and its uses. Check project rules, pending changes,
references and the nearest relevant check. For a defect follow
[bugfix](WORKFLOW.md#bugfix-with-red-test). Apply
[simplification consent](CONTRACT.md#simplification-consent) **before any
edit or implementation assignment**.

Before calling a wording change local, check how others use the text.
Suppose a saved filter compares a stored category name with the current
label. Correcting a typo in the label hides matching items. If the filter
compares stable IDs, the same correction leaves those items visible.

If a shared contract is affected, pause and read the
[full procedure](CONTRACT.md#two-phase-procedure) before investigating
further. If the request overlooks a consequence, show the evidence.
Compare options on the same input for both sides. For instance, a separate
display label could preserve existing matches. The requester may control
only one side. Explain who can change each agreement and recommend a
permitted solution before asking the owner to choose.

For an eligible correction, show the exact change and how you will verify
it. Ask one direct question that includes the three steps to skip. Use the
complete question wherever the owner can answer it.

> The typo is in the label for category 7. I checked that filters store
> and compare the ID. I'll review the diff and reopen a saved filter to
> verify the corrected label and the same list of items.
>
> May I change just that label from “Reciepts” to “Receipts” without a
> separate interview, specification and plan?

Wait for the owner's reply. After consent and any required local decision,
make only the shown correction. Check the diff and references. For another
typo outside the request, leave it untouched and mention it separately.
For a [patch handoff](CONTRACT.md#patch-handoff), report observed results
and limits. Branches, commits, PRs, tracker writes and background QA
require their own authority.

## Escalation and diagnosis

Compare the closest working and failing cases through their actual callers.
Predict an observation that separates the likely causes. Inspect the same
inputs at each boundary up to the first divergence. For instance, if an
order appears in the count but disappears from a filtered list, check the
list input before blaming loading. If present, compare the effective method
used by the count with the value read by the filter, including its fallback.
Revise disproved explanations and affected checks.

Before changing course, [reassess impact](CONTRACT.md#discovery-contract).
Show what has changed and where. For a new dependency, check which
options comply with all applicable rules before asking for a decision.
Reapply [the decision rules](CONTRACT.md#workflow-for-changes)
before further edits or assignments. Preserve valid evidence and decisions
within scope. For review feedback, verify the finding against actual callers
and governing rules. A new suggestion does not expand the owner's request.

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
