# Writing and maintaining documents

Use the [task router](ROUTES.md#task-router) and the
[workflow for changes](CONTRACT.md#workflow-for-changes) to establish what
you may prepare or change. Analysis alone is read-only. For a specification,
begin with the [interview](#specification-interview).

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

Use the [specification template](SPEC_TEMPLATE.md) for standalone and feature
specifications. For other documents, select the sections that answer real
questions. Even a single wording fix is subject to the
[workflow for changes](CONTRACT.md#workflow-for-changes). Check
[simplification consent](CONTRACT.md#simplification-consent) before taking
the shorter route.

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

Preserve presented and approved specifications and plans under the
[file identity rules](WORKFLOW.md#feature-approval-check), even for a typo.
Their metadata describes the state at presentation. Record later decisions and
progress in the existing conversation, task or handoff. Preserve the earlier
version when preparing a revision.

After implementation, compare affected documents with the actual diff and check
results. Update mutable descriptions, links and relevant metadata, preserving
the approved inputs above. Distinguish implemented behavior from verified behavior
and remaining gaps; do not mark completion merely because the document was written.
Check affected dependent documents for conflicting
contracts or instructions, within authorized access and edit scope.

Follow project conventions for versions and status. Distinguish fixing your
own error within the agreed result from a new request to edit a document.
Check the [workflow for changes](CONTRACT.md#workflow-for-changes) for the next
permitted action. Preserve useful decision history without logging every typo.

Before handoff, check that the intended reader can act, claims match their sources,
terms and links are clear, acceptance is observable, and unresolved decisions and
verification limits remain visible. For a delivered patch, carry the
[acceptance verdict and outstanding release checks](CONTRACT.md#patch-handoff)
into the handoff and final reply. Report only checks actually performed.

## Engineering specification

Before drafting, follow the [workflow for changes](CONTRACT.md#workflow-for-changes)
and [specification interview](#specification-interview). Use the pinned
[template](SPEC_TEMPLATE.md) and [worked example](SPEC_EXAMPLE.md). Preserve
the metadata and the seven section headings in order. Translate headings and
content consistently. Use one term for each concept, short sentences and an
explicit subject for each action. These writing principles draw on ASD-STE100.
Preserve identifiers, units, values and agreed meanings across languages.

Open with the result, why it matters and the exceptions. Keep technical
detail where it explains a decision, a constraint or a check. State the
rule in the requirement and give the full scenario once in the specification.
Refer to it where needed. A second description can silently drop an exception.

Before assigning a requirement ID, decide where the promise ends. Preserve
the documented contract at its observable interface. A passing mention of
a consumer belongs in context or constraints. Record the unconfirmed link
there and continue. If the owner or contract requires an outcome at that
consumer, keep it as a requirement and describe the check. Name any missing
access and mark that check open. Resolve material choices about scope or
acceptance with the owner in the interview.

Compare supplied documents with the request and template. Reuse an applicable
approved specification unchanged, even below version 1.0. In a requested
revision, preserve the original, its references, exclusions, requirement IDs
and decisions. Distinguish retained content, additions backed by named sources
and changes to behavior. Summarize substantive and editorial changes separately.

Check [specification readiness](#specification-readiness) before sharing the
first text or link. When seeking approval, show the version and the exact chat
text or file path. For a file, include the full `spec_id` from the
[feature approval check](WORKFLOW.md#feature-approval-check) in that message.
A specification-only request ends with the document.

## Specification readiness

Apply these checks to new, supplied and resumed work before the first handoff
of each revision. Keep working drafts internal.

1. **Check the basis for writing.** Verify the [interview](#specification-interview)
   and the [workflow for changes](CONTRACT.md#workflow-for-changes). Before
   writing, check the project's document language, location, permissions and
   format. Resolve any conflict between a mandatory format and template
   version 1 with the owner first. For chat-only delivery, create no file.
2. **Read as an implementer.** From the opening of section 3 alone, can you
   explain who acts, how the result follows, why this approach fits and what
   it preserves? Trace each requirement to evidence or a decision. Where could
   two readers infer different defaults, limits or failure behavior? Explain
   each material rule where it shapes the solution. Cite its source, show
   which option it rules out and say how to check compliance. Illustrate
   the choice once and refer back to it elsewhere.
   Does a requirement promise more than its check can establish?
   For example, [matching output bytes](SPEC_EXAMPLE.md#r2) cannot establish
   that another system imported them.
3. **Read as a tester.** For each promise on each branch, imagine a specific
   implementation that breaks it while the other promises hold. Apply the
   checks in section 6 using only the specification. Can you identify the
   starting data, permissions, steps and expected result for every case?
   State shared conditions once before a group. Which check fails for the
   mistake you imagined and why? If none does, fix the input, expected
   result or observation point before sharing.
   Check each material risk this way. If a
   [project rule](CONTRACT.md#discovery-contract) specifies the source of a
   decision, check that source as well as the visible result.

   For partial views, can readers predict the saved result from section 3?
   Check the edit and affected guarantees in storage and on reuse.
4. **Recheck the whole revision.** For complex work, use a separate reader
   when feasible. Verify findings, fix confirmed gaps and recheck affected
   examples before sharing. After a decision changes, align the summary,
   requirements, exceptions, contracts and QA cases. Mark superseded choices
   as history. Return to the interview for a changed scenario. If a source,
   permission or budget is missing, name the affected conclusion and what
   remains to check. Continue independent checks within scope and budget.

Present when the implementer can plan without guessing and no unresolved
question changes scope, feasibility or acceptance. Default to **1.0** and
**In review** for the first ready specification unless project conventions
or existing numbering apply. When delivering a file, keep the chat summary
brief. Give the proposed decision, outcome, boundaries and a decisive check
with its source in the conversation's language. Explain why any remaining
question can wait. Distinguish proposed checks from actual results.

## Specification interview

Use the same interview for standalone and feature specifications. A complete brief
or a request to “write a draft” still calls for this conversation. On resumption
reuse the confirmed scenario and answers that still apply under the
[workflow for changes](CONTRACT.md#workflow-for-changes).

1. **Check the brief.** Ask the owner about missing intent or scope before
   detailed research. Investigate technical facts yourself. Use the
   [Discovery Contract](CONTRACT.md#discovery-contract) to check the brief
   against sources, calls and consumers. Look for a call or explicit
   requirement before asking about an external consumer. A mention alone
   is background. Trace nested UI states through the service to its
   endpoint where accessible.

   Compare the intended edit with the actual write. Who reads it next?
   Suppose a form shows `20` for a stored price of `19.95`. If renaming
   the product saves the displayed values, the form still shows `20` but
   the next order reads `20` instead of `19.95`. A write confined to the
   name rules this out.
2. **Show your understanding.** Before the first scenario question, check
   each option against the affected projects' rules. Even keeping a result
   unchanged can violate the rule that determines it. Cite any rule an option
   would break and say who would need to amend it or approve an exception.
   After discovery, explain the goal, the evidence, any discrepancy and a
   condition the owner might miss. Cite real examples and label hypothetical
   ones. On the same input, show the starting state, what the requested
   action alone changes and what stays the same. Support objections with
   evidence and explain who would be affected and how. For material choices,
   compare viable options and the guarantees at risk. Recommend a compliant
   option and explain why. Give reasons for delegated choices too.
   Resolve consequential [questions](#requirements-interview) and ask the
   owner to confirm or correct the scenario before you draft.
3. **Wait for the owner.** Apply the
   [rule for starting a specification](CONTRACT.md#workflow-for-changes).
   One reply can explicitly confirm the scenario and settle all material
   questions. Silence, a partial answer or delegation of a technical choice
   cannot supply a missing decision. Until both conditions hold, do not draft
   in chat or a file, assign the draft or present it disguised as a question.
4. **Recheck after each answer.** Keep answers that still apply and ask only
   for outstanding decisions. After a correction or discovery of a new path,
   inspect the relevant call or data again. Trace a concrete input through
   the affected path, including failure and recovery. Do this before showing
   the revised scenario or asking another question. Cite any new evidence,
   explain what changes and what stays the same, then wait for explicit
   confirmation of the revised scenario.

**Discussion while blocked.** Request a missing authoritative source and
name the decision it blocks. Continue independent research. Share interim
text comparing options before resolution only when the owner explicitly
asks for it. Explain the gap and consequences, omit any approval request
and return to the interview when the evidence arrives.

Once permitted, write the [engineering specification](#engineering-specification)
with the decisions, reasons and checks. Omit the transcript. Apply
[specification readiness](#specification-readiness) before sharing it.
See the [worked interview](#worked-interview).

### Requirements interview

These questions are part of the [specification interview](#specification-interview).
The [workflow for changes](CONTRACT.md#workflow-for-changes) governs drafting.

- First resolve anything that prevents describing a testable result. Then
  address choices that change scope, design or acceptance. If a consumer
  can preserve the outcome independently, explain what its owner could
  change and which actions or checks lie outside your scope.
  Invite alternatives. Give units and boundaries where relevant. Ask
  dependent questions in order. Reuse decisions. Background details can wait.
- Check who has access, which journey they can complete and how they recognize
  success. Cover relevant variants, empty states, errors and interruptions.
  Keep supplied measures. Ask for missing required measures, thresholds
  or comparisons. Leave unspecified optional metrics unset. A defect usually
  needs a reproducer and regression check. Include analytics only when supplied
  or required.

## Worked interview

This fictional example follows an order export through a change in scope.

> **Owner** — We need tab-separated values (TSV) for manual exports. Keep
> the CSV output used by our scheduled job unchanged.

**Discovery.** The scheduled job calls `orders export` without options and reads
comma-separated values (CSV). The command supports only CSV. Its writer sends
rows to standard output as it reads them. Reusing that approach for TSV could
leave a partial file if a later order lacks a quantity. An older guide also
mentions a sales spreadsheet. Neither the job nor its configuration shows
where that spreadsheet gets its data.

> **Agent** — I checked the job. It relies on the default, so `orders export`
> should still write the same CSV bytes and exit with status `0`. An operator
> could choose `orders export --format tsv` to get order IDs and quantities
> in input order.
>
> Suppose the batch contains `A102 × 5`, `A101 × 2` and `A103` with no quantity.
> Skipping the last order would leave a file that looks complete. I recommend
> checking the whole batch first. Standard output would stay empty, with no
> header. The command would name `A103` and the missing quantity on
> standard error and exit with status `2`. After you set the quantity to `3`,
> retrying would give the header and all three rows in that order, with status
> `0`. Before I draft the specification, does that match what you need?
>
> **Owner** — Yes, I confirm that scenario. Reject the whole batch if a
> quantity is missing.

The owner's answer permits [drafting](CONTRACT.md#workflow-for-changes).
The three orders expose sorting by ID in either direction. A missing final
quantity also exposes a writer that emits two valid rows before failing.
The owner approves specification 1.0, then expands the request before
implementation.

> **Owner** — Send that file to the warehouse and the delivery service too.

**Further discovery.** Both adapters can send a file. The receiver contracts
provide access to the received bytes and a receipt. The warehouse test
environment is online. The delivery test environment is offline.

> **Agent** — A receipt alone could hide a change to the line endings.
> I recommend checking the actual file at each receiver. With the same
> missing quantity on `A103`, TSV would still fail before the header.
> After you restore `3`, the warehouse and delivery service should each
> receive the exact TSV bytes for `A102`, `A101`, `A103` in that order
> and confirm receipt. The scheduled job would still get its original CSV.
> If only the warehouse is online when we test, we can verify its receipt
> and leave delivery open. Does that cover the revised scenario?
>
> **Owner** — Yes. Keep the export rules and verify both receipts and files
> independently.

The agent preserves 1.0 and presents [specification 1.1](SPEC_EXAMPLE.md)
for a separate decision. Its approval and the planning check precede the
[worked plan](WORKFLOW.md#worked-plan).

## Ticket for humans

Use when drafting or updating a task for QA, product, operators or engineers.
Follow the [workflow for changes](CONTRACT.md#workflow-for-changes) for project
edits. Use the user's or project's language. When no external write is requested,
return the requested ticket in chat or an authorized local file.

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
