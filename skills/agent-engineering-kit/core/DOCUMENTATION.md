# Writing and maintaining documents

Apply these rules when a selected route or the user calls for documentation.
They govern the requested artifact; they do not create a specification, interview,
approval gate or ticket for every edit. Routing and authority remain in
[CONTRACT.md](CONTRACT.md) and [ROUTES.md](ROUTES.md).

## Reader and purpose

Identify who needs the document and what they must understand or do after reading.
Reuse an applicable existing document and the project's conventions before
creating another source of truth. Choose the appropriate kind:

| Kind | Essential content |
| --- | --- |
| Specification | Intended outcome, scope, observable behavior, constraints and acceptance |
| System reference | Verified current behavior, boundaries, dependencies and limitations |
| How-to or runbook | Preconditions, ordered actions, expected results and recovery where relevant |
| Decision record | Context, alternatives, chosen approach, reasons and consequences |
| Task description | Reader-facing change, Impact and actionable acceptance cases; see ROUTES |

A specification describes intended behavior; a reference describes observed
implementation. Keep both when they serve distinct needs, linking between them.
Do not silently replace an accepted requirement with whatever the code currently
does. Record discrepancies and resolve material changes through the existing route.

## Evidence and prose

- Start with the outcome or question the reader needs answered. Use concrete
  subjects, direct verbs and short connected explanations. Remove filler,
  unsupported evaluations and bureaucratic phrasing.
- Explain why significant choices were made, alongside their effects. Name
  relevant boundaries and interactions instead of copying classes into prose.
- Separate observed facts, accepted decisions, proposals and unknowns. Cite the
  relevant source or repository location; identify inaccessible or stale evidence.
  Do not invent behavior, measurements, examples presented as real results, or
  approval. Describe actual API responses from handlers and checks, using comments
  only as supporting evidence; distinguish desired changes from current behavior.
- Explain unfamiliar terms on first use. Match the reader's and project's
  language, preserving exact identifiers needed to find a source or run a command.
- Prefer explanations to copied implementation. Use short code, payload or command
  examples when syntax is essential; make placeholders and example status explicit.
  Link to implementation for detail that changes with the code.
- Use a table for mappings or state/trigger/result comparisons and a diagram for
  a flow or relationship when it improves understanding. Avoid duplicating a long
  narrative in a diagram. Link visual claims to the relevant design when available.
- Keep links usable in the destination. Prefer repository-relative paths for
  repository documents; avoid machine-specific paths and private material in
  distributable documentation. Never assume a particular tracker or design tool.

## Adaptable outlines

Use the [specification template](SPEC_TEMPLATE.md) for a standalone specification
or the preparation phase of a substantial feature. For other documents, select
the sections that answer real questions. Keep the effort proportionate to the
task. A wording fix needs the direct-work route and its ordinary checks.

For a system reference, explain purpose, responsibilities, interaction/data flow,
public contracts, operating constraints and known limitations, grounded in the
implementation inspected. State the inspected revision or date when freshness
matters. For a how-to, state prerequisites, steps, observable success and relevant
failure/recovery paths. Do not invent a UI or product KPI for a technical system.

## Lifecycle and consistency

Use project conventions for proposed requirements. For specifications, follow
[specification readiness](#specification-readiness). An approved status requires
an actual owner decision about that version. Retain decisions and record
significant deviations with their reasons and effects. Preserve unresolved
questions with an owner or next action when known. A follow-up link alone
cannot resolve a blocking decision.

For files currently presented for approval or used as approved specification/plan
inputs, follow the [file identity rules](WORKFLOW.md#feature-approval-check).
Their metadata describes the state at presentation. Record later decisions and
progress in the existing conversation, task or handoff, without changing those
bytes or requiring a new file. Intentional revisions use the existing approval
procedure even when the file path stays the same.

After implementation, compare affected documents with the actual diff and check
results. Update mutable descriptions, links and relevant metadata, preserving
the approved inputs above. Distinguish implemented behavior from verified behavior
and remaining gaps; do not mark completion merely because the document was written.
Check affected dependent documents for conflicting
contracts or instructions, within authorized access and edit scope.

Use project version/status conventions for substantive documents. Revise material
requirements and approvals under CONTRACT; routine corrections to mutable
documents within accepted scope need no extra approval. Preserve useful decision
history without logging every typo. Do not introduce mandatory Git tags, additional
reviewers, age-based deletion or automatic publication as documentation rituals.

Before handoff, check that the intended reader can act, claims match their sources,
terms and links are clear, acceptance is observable, and unresolved decisions and
verification limits remain visible. For a delivered patch, carry the
[acceptance verdict and outstanding release checks](CONTRACT.md#patch-handoff)
into the handoff and final reply. Report only checks actually performed.

## Engineering specification

Apply [specification readiness](#specification-readiness) to every new or revised
specification before sharing its first text or link, including on resumption.
Use the [template](SPEC_TEMPLATE.md) from the pinned runtime and its
[worked example](SPEC_EXAMPLE.md). Preserve the document metadata, seven section
headings and their order. Translate the headings and content consistently into
the project's document language. Use the same term for each concept, short
sentences and an explicit subject for each action. These plain technical writing
principles draw on ASD-STE100. Keep exact identifiers, units, values and the
meaning of agreed wording across languages.

When the user supplies a specification or draft, compare it with the template
and confirm its applicability to the current request. Keep the source reference,
exclusions, requirement IDs and recorded decisions. Fill factual gaps from named
sources. In the revision, distinguish retained content, source-backed additions
and changes to behavior. List editorial rearrangements separately from decisions
about behavior. Include a concise list of changes with the ready revision.
Reuse a complete, applicable approved specification unchanged, even if its
version is below 1.0. A material requirements change reopens
approval for the affected scope under the [contract](CONTRACT.md#two-phase-procedure).

When presenting a version for approval, give its version and text or link.
For a new or revised file on the two-phase feature route, include the full
`spec_id` from the [feature approval check](WORKFLOW.md#feature-approval-check)
in the same message. A request limited to the document ends with that document.

## Specification readiness

Keep working drafts internal, even for discussion. Share observations, focused
questions and brief comparisons while investigating. Continue available checks
without asking permission for each pass. If the owner explicitly requests an
interim draft or options, label it a draft, explain the gaps and consequences
and omit the approval request. Apply the full procedure when finishing it.

1. **Check assumptions.** Compare the goal with current behavior, constraints,
   decisions and affected consumers. Reuse valid evidence. For each material
   gap, identify what would confirm or refute the assumption and check the
   available sources. Revise dependent requirements when evidence contradicts
   them. If inconclusive, seek the next observation that separates the options.
2. **Resolve choices.** Make and justify decisions the owner delegated. Before
   drafting or saving the first revision, use the
   [requirements interview](#requirements-interview) for remaining material
   choices and wait for answers. After each answer, recheck affected paths.
   If a source or permission is missing or the budget runs out, name the
   dependent conclusion and what remains to check. Pause only the affected
   work and continue independent checks within budget.
3. **Test the working text.** As an implementer, trace each requirement from
   its source or decision to the observable result. Where could two readers
   choose different defaults, boundaries, error handling or behavior for an
   existing consumer? As a tester, check each requirement's conditions, action
   and expected result. For each material risk, look for a plausible faulty
   implementation that would pass. Refine the input and expected result to
   expose it. For complex work, use a separate reader when feasible and verify
   findings. Investigate or ask about newly discovered gaps, revise the text,
   recheck affected scenarios and reread the whole document for consistency.
4. **Present when ready.** The implementer can plan without guessing required
   behavior. Each requirement has a check, those checks catch the identified
   material errors, and no remaining question changes scope, feasibility or
   acceptance. Leave internal implementation choices to the plan. Default to
   version **1.0** and **In review** for the first ready specification. Respect
   explicit project rules and existing approved revision numbering. In the
   conversation's language, summarize the outcome, boundaries, decisions for
   approval and a decisive check with its source. Match remaining questions to
   the document and explain why they can wait.

Use the existing conversation or document. No fixed number of passes, questions
or additional reports is required. Distinguish proposed checks from actual results.

## Specification interview

Use for a requested standalone specification or when requirements need focused
owner discussion, not as an obligatory opening for every task.

Research supplied documents, designs and affected code before preparing the
[engineering specification](#engineering-specification). For a relevant UI
flow, inspect nested states and trace data through its service to the actual
endpoint/method where accessible. For other platforms, trace the corresponding
boundary. Record inaccessible sources as limits rather than inventing details.
Reuse earlier analysis and answers before preparing questions.
For a standalone specification, use the [Discovery Contract](CONTRACT.md#discovery-contract)
to ground acceptance criteria and checks in relevant real examples.

For both standalone and feature specifications, follow
[specification readiness](#specification-readiness). Limit discussion to the
requested scope. A requirements answer settles a choice. Approval of the
presented specification remains a separate decision.

### Requirements interview

For a substantial task, use the outcome the owner has already described. If the
outcome still needs the owner's definition, start the interview by asking what
a user should be able to do or observe, or what technical result should be
verifiable. If the description is partial, ask only about gaps that affect the
outcome, scope or acceptance. Investigate technical facts in the available
sources.

Use the research to identify ambiguities, contradictions, missing scenarios and
gaps that prevent acceptance. Check the purpose, relevant success measures,
variants, errors, interruptions, reused behavior, Impact and architectural
choices. For acceptance, establish the surface the reader uses, the conditions
they need, the action they take and the result they can observe. Being part of an
epic is not itself a scope defect.

| Priority | Consequence | Handling |
| --- | --- | --- |
| Blocking | A safe or testable requirement cannot be decided | Ask before dependent conclusions or implementation |
| Material | Changes scope, architecture or acceptance | Resolve with the owner or under explicit delegation |
| Contextual | Adds background without changing the task | Optional, never delay a ready specification |

Present a short summary of consequential gaps, not the entire investigation.
In ordinary preparation, group related independent questions into small batches,
typically up to three. Ask dependent questions in sequence. In an
explicitly requested or necessary deep interview, ask one question at a time.
Explain the gap and consequence, propose a source-backed option when available,
and invite a choice or alternative. Use a relevant real example when it helps
explain the choice. See the [Discovery Contract](CONTRACT.md#discovery-contract).
Make each question self-contained. Name the affected object and property, give
alternatives with units, and specify when a duration starts or where a limit applies.

After each answer, check which material scenarios still need a decision,
including relevant empty, failure and recovery paths. Identify the source, answer
or delegation that settles each material outcome. Ask a follow-up when different
plausible answers would change the outcome, scope or acceptance.

Do not manufacture a metric or treat "improve" as a measured success condition.
When a metric is required, identify its measure and threshold, baseline or
comparison. Otherwise mark it not set without blocking independently testable
behavior. A bug's acceptance normally concerns the reproducer and regression;
ask for a product KPI only when the task requires one.

Record answers in the relevant specification and requested task description,
including why a significant choice was made. Preserve unanswered decisions with
their priority, consequence and owner/next action when known. Pause only dependent
work. Once material choices are settled, prepare the working text and check
[specification readiness](#specification-readiness) before sharing it.

Use source-backed requirement IDs, scenarios, relevant state tables, data/error
contracts, flags, nonfunctional constraints and acceptance checks. Include
analytics only when supplied or required. Label unknown metrics honestly. Save
requested documents only within authorized paths. A document request does not
authorize code.

## Ticket for humans

Use when drafting or updating a project task for its intended readers: QA,
product, operators or engineers. The method works for issues, tickets and local
task files, regardless of tracker. Use the user's or project's language. A tracker is
optional: return a draft in chat or an authorized local file when no external
write is requested. Do not create a ticket for every engineering change.

For preparation, use requirements and recorded decisions. After implementation,
use the original ticket, owner answers, actual diff and executed case results.
Preserve product intent; separate observed implementation details in an update.
Do not simplify the engineering specification to make the ticket shorter.

Cover these sections in proportion to the task:

- Outcome and user-visible changes, with supplied success metrics or “not set”.
- Experiment/flag, analytics and design links when relevant.
- Technical reference: specification link and a short architecture note.
- Decisions resolved during analysis, when there are any.
- Impact: affected screens/flows, preserved behavior and user-visible risks.
- QA cases: preconditions, action and expected result, one surface per case;
  include relevant happy path, empty/error states, variants and regression.
- Readiness/completion checklist based on actual evidence.

Give each applicable section a disposition: supported content, an unresolved
question, confirmed not applicable, or a linked follow-up task. Missing behavior
is an explicit gap, not a guessed QA expectation. Do not mark absent metrics,
untested cases or missing designs complete. Before external publication, present
the complete reviewable draft with remaining gaps and their effects; use existing
publication authority or obtain it if missing. An authorized draft may retain
unresolved questions. Publishing it does not mark it ready or permit dependent
implementation before required decisions and approvals. Never assume a tracker
is connected.

For product/QA sections, use user-facing language and keep internal type names,
file paths and implementation details in the technical reference. A reader without
code access should understand the change and perform its product QA scenarios.
For engineering tasks, describe acceptance using the tools, access and precise
identifiers that the intended technical reader needs.

### Task description style

- Lead with why the task exists and the observable change. Organize behavior in
  the order the reader encounters it. One item describes one meaningful change;
  do not impose a minimum item count or turn this section into a coding checklist.
- Describe the relevant surface explicitly. For technical work, this may be an
  API, command, build or operating procedure rather than a screen. Technical
  identifiers are appropriate when the intended reader needs them to act; explain
  them and keep unrelated implementation detail in the engineering reference.
- Explain unfamiliar product terms on first use. Preserve established terms when
  they are more precise than a vague paraphrase. Do not use class names, JSON
  fields or log tags as substitutes for explaining product behavior.
- For visual differences, name the variant, relevant layout and exact design
  reference when available. "Large" or "compact" alone does not define behavior.
  If the design is missing, state the gap instead of inventing dimensions.
- Describe Impact through affected flows or contracts, preserved behavior and
  practical risks. A task with no user interface still has technical consumers;
  absence of UI does not make Impact automatically inapplicable.
- Make acceptance cases independently usable: preconditions, named surface,
  action and expected result. Put the main scenario in execution order, followed
  by relevant errors, variants and regressions. Keep analytics cases only when
  events are part of the requirements. Link a fuller test plan when one exists.
- Separate expected results from executed results. A checklist is not evidence
  that tests ran. An undefined error response is an open question, not permission
  to invent a notification or fallback. Record resolved analysis questions only
  when there are actual decisions; omit empty sections.
- When a specification exists or is required by the route, link it, including
  branch/revision where needed to find an unmerged document. Add a short technical
  summary when helpful; do not paste or weaken the specification to make the task
  description shorter. Task writing alone does not require a specification.

For example, replace "add retry handling" with "Export screen: after a failed
upload, Retry sends the same selected file again" only when that behavior is
established. An acceptance case adds the network/account preconditions and the
observable result. For a CLI task, identify the command, input and exit/output
contract instead. Never turn an illustrative example into a new requirement.

Before handoff, verify that readers can understand the change and perform the
cases using the description and linked sources, that supplied metrics have real
success conditions, and that claims of readiness match the evidence. Adapting
formatting or writing a draft does not authorize tracker creation or publication.
