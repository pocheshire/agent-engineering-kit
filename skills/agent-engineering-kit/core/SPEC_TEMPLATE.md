# [Outcome] specification

**Document metadata**

| Field | Value |
| --- | --- |
| Template version | 1 |
| Specification version and date | [1.0 · date of first ready version] |
| Status | [In review] |
| Readers | [People who will use this document and their roles] |
| Sources | [Requirements, design, code, decisions, or original specification] |

Follow project conventions and the numbering of approved revisions when they
apply. Use Draft for an explicitly requested intermediate version.

While this version awaits a decision or serves as an approved input, keep its
bytes unchanged. Record the owner's decision in the existing conversation or task
under the [file identity rules](WORKFLOW.md#feature-approval-check).

## 1. Goal and scope

Describe the intended outcome. List what the change includes and excludes.
State any supplied success measure and the conditions for its use.

## 2. Current behavior

Describe relevant observed behavior and name the supporting sources. Identify
any existing commitments or material evidence gaps.

## 3. Required behavior

Use a stable ID for each requirement. Include the applicable access, state or
other preconditions, the action and a result the reader can observe. Include
relevant errors, empty states, interruptions and variants.

### R1

- **Conditions** — [Preconditions]
- **Action** — [What the user or system does]
- **Observable result** — [Expected result]

## 4. Contracts and constraints

Specify relevant interfaces, data, errors and responsibilities. State technical
or product constraints that affect implementation or acceptance.

## 5. Impact and risks

Name the affected consumers, dependencies and behavior to preserve. State any
compatibility change or risk that affects the agreed result.

## 6. Acceptance criteria

Link each check to at least one requirement ID. Give every requirement an
observable check. State the conditions, action and expected result. For each
material risk, choose an input that exposes a plausible violation of the
promised behavior. Keep implementation order in the separate plan.

| Requirement ID | Verification | Expected result |
| --- | --- | --- |
| [R1](#r1) | [Action or check] | [Observable pass condition] |

## 7. Decisions and open questions

Record decisions and their sources. Explain why any remaining question can
wait and who can resolve it when known. In a requested draft, identify gaps
and their consequences. If a section does not apply, keep its heading and
give a brief reason in that section.

Before sharing the finished document, check [specification readiness](DOCUMENTATION.md#specification-readiness).
Trace scope boundaries and guarantees to their sources and checks. Resolve
any gap that changes what to build or how to accept it.
