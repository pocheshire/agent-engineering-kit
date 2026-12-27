# [Outcome] specification

**Document metadata**

| Field | Value |
| --- | --- |
| Template version | 1 |
| Specification version and date | [1.0 · date of first ready version] |
| Status | [In review] |
| Readers | [People who will use this document and their roles] |
| Sources | [Requirements, design, code, decisions, or original specification] |

Before drafting, follow the [interview](DOCUMENTATION.md#specification-interview)
and [workflow for changes](CONTRACT.md#workflow-for-changes). Respect project
conventions and the numbering of approved revisions.

While this version awaits a decision or serves as an approved input, keep its
bytes unchanged. Record the owner's decision in the existing conversation or task
under the [file identity rules](WORKFLOW.md#feature-approval-check).

## 1. Goal and scope

Lead with the result, who needs it and why. State the exceptions and what
stays outside the change. How will readers recognize success? Give any
agreed measure and the conditions for its use.

## 2. Current behavior

Trace a verified example to the point where behavior diverges from the goal.
Name the source, existing commitments and any material gaps in the evidence.

## 3. Required behavior

First explain the solution in a short narrative. Who acts, how does the
action produce the result, why choose this approach and which existing
guarantee does it preserve? A reader should understand this before the list.

Give each requirement a stable ID and state the rule briefly. Spell out
distinct results even when they share an ID. Separate actions with different
failure outcomes. Include relevant access rules, errors, empty states,
interruptions and recovery. Refer to the [full cases](#6-acceptance-criteria)
for concrete inputs and steps.

Do not use “everything else stays the same” as a requirement. Name each
specific guarantee and the interface where it can be checked. If a guide
merely mentions a consumer, put the unconfirmed link in section 4. Promise
a result at that consumer only when the owner or contract requires it.

### R1

- **Conditions** — [Preconditions]
- **Action** — [What the user or system does]
- **Observable result** — [Expected result]

## 4. Contracts and constraints

Include technical details where they explain a choice, constraint or check.
Specify interfaces, data, errors, responsibilities and compatibility limits.
Distinguish documented guarantees from observed calls and their results.
Where a project rule affects a choice, cite its source, explain what would
violate it and show how to check the chosen approach.

## 5. Impact and risks

For each material risk, name the affected consumer, how the change could
harm them and which behavior must remain intact.

## 6. Acceptance criteria

Link checks to requirement IDs. Describe each scenario in full once in this
document. A reader with only this specification needs the starting data,
permissions, steps and observable result, including for exceptions. Put
shared conditions before a group of cases. For each promise on each branch,
imagine a specific mistake. Which check here would catch it?

To check preservation, choose a supported input that normalization would
change and compare the exact output. To check priority, give the competing
sources different values. Suppose a ticket must print a custom time as
entered. With a default of `9:30` and an entry of `8:05`, require exactly
`8:05`. This catches both reformatting to `08:05` and printing the default.

If two rules agree on every valid input for that branch, inspect the required
source or condition directly. Do not extend the contract to make a test work.

If a required check needs unavailable access, specify what is needed and
mark verification open. Keep work order in the separate plan.

| Requirement ID | Verification | Expected result |
| --- | --- | --- |
| [R1](#r1) | [Action or check] | [Observable pass condition] |

## 7. Decisions and open questions

Record who made each decision, its source and why it matters. Identify
proposals awaiting approval. Explain why remaining questions can wait and
who can resolve them when known. If a section does not apply, keep its
heading and give a brief reason there.

Before sharing the finished document, check [specification readiness](DOCUMENTATION.md#specification-readiness).
Trace scope boundaries and guarantees to their sources and checks. Resolve
any gap that changes what to build or how to accept it.
