# Portable workflow records

AEK's offline workflow helper reads JSON and prints JSON. It does not execute
project checks, start models, delegate to agents, activate native goals, write
records, or grant permissions. Run it with Python 3.9 or newer:

```sh
python3 -B skills/agent-engineering-kit/core/aek.py work template task
python3 -B skills/agent-engineering-kit/core/aek.py work template attempt
python3 -B skills/agent-engineering-kit/core/aek.py work validate task.json
python3 -B skills/agent-engineering-kit/core/aek.py work validate - < attempt.json
python3 -B skills/agent-engineering-kit/core/aek.py work next --task task.json --history attempts.json
python3 -B skills/agent-engineering-kit/core/aek.py work stability --required cases.json --min-repeats 3 run-1.json run-2.json run-3.json
```

`template` also accepts `run`, `delegation`, and `modernization`. Its output is the
canonical small synthetic example of each record shape. Examples deliberately
contain unknown observations, pending checks, missing capabilities, or unfinished
migration receipts. They establish structure, never actual execution or readiness.
Capture stdout in a file only when that write is within your authorized scope.
The module can also run directly as `python3 -B .../core/workflow.py ...`; importing
it exposes `main(argv)`, `validate`, `assessment`, `task_digest`, `next_action`,
`stability`, and `template`. Helpers return dictionaries; `main` emits JSON and
returns an exit code.

For a complete synthetic task-to-history example, run the installed helper's
`aek.py work next --help`. Its executable Python block uses only the standard
library and `template`/`validate` commands, and takes the installed helper path
and an authorized empty directory. It demonstrates two linked attempts and
cumulative usage without claiming real checks or completion. The installed
help is self-contained; this repository document is not required to use it.

Every record has integer `version: 1`, a `kind`, and a nonempty `id`. Versions and
counts reject booleans; counts are nonnegative integers; numbers must be finite.
IDs in each collection must be unique. Unknown usage is explicit `null`, never
zero. Duplicate JSON object keys, invalid input, missing required fields, or
unsupported kinds produce a JSON error on stdout and exit 2. The result fields
and codes below apply to the pinned helper.

| Command | Exit 0 | Exit 1 | Exit 2 |
| --- | --- | --- | --- |
| `template`, `validate` | Example or structurally valid record. Inspect `ready` where supplied. | — | Invalid input |
| `next` | Valid assessment. Read `action` for `continue`, `stop`, or `complete`. | — | Invalid input |
| `gate` | Current file IDs match the supplied approved IDs for this transition. | A decision is pending. | Invalid input |
| `stability` | `stable` | `unstable` or `insufficient` | Invalid or incomparable input |

Additional metadata fields remain part of the record digest and must contain
finite JSON values. Help follows the usual command-line convention.

## Tasks and attempts

A task states the outcome and nonempty check catalog. Each check has an ID,
invariant, and explicit `mandatory` boolean; at least one is mandatory. Authority
lists granted `read_scope` and `write_scope`, the corresponding required scopes,
and granted/required publication booleans. Scope membership is exact symbolic
membership: `src` does not include `src/a.py`. The helper does not infer filesystem
containment or host permissions.
The host and human must verify that the recorded grants are real.

Budgets contain positive attempt and elapsed-second caps and an optional positive
token cap (`null` or omitted means no explicit token cap). `checkpoints` are named
planning checkpoints; they do not stand in for checks or review receipts.
`independent_review_required` is explicit. Optional `nativeGoals` is host metadata;
the helper always reports `native_goals_activated: false`. A recorded request is
not a host activation.

History is a JSON array in chronological order, including every failed attempt.
Each attempt carries the task ID, canonical `task_digest`, sequential number
starting at 1, and `previous_attempt_digest` (null for the first attempt). Obtain
the digest through `validate`'s output or the importable digest helpers, not by
hashing the JSON file's bytes. Canonical hashing uses sorted JSON keys, compact
separators, and SHA-256. Whitespace and key order do not affect the digest;
additional object fields do. One history supports one unchanged task object.
Code revisions belong in `attempt.revision` and do not require a changed task.
Do not omit retries:
the chain detects gaps within supplied history, but cannot discover a concealed
history or authenticate the start of a task.

After an approved task-contract change, keep the old task and history unchanged
and continue checking manually in an existing task record, handoff or chat.
Identify the changed requirement, its decision and the old records. Carry all
usage and attempts from the start, original caps, open findings and review
requests, remaining checks and applicable approvals. Preserve unknown usage and
the original stop conditions. Verify the revised requirements and any mandatory
review at the current code revision. Keep both versions of the requirements and
their decisions available to the next worker. Follow
[Outcome and checkpoints](../skills/agent-engineering-kit/core/WORKFLOW.md#outcome-and-checkpoints).

Attempts record revision, author, actual check outcomes, structured findings,
remaining delta, failure fingerprints, usage, and optional independent review.
The `review` key is mandatory, with null when no receipt exists. The
`previous_attempt_digest` key is mandatory, including null for sequence 1.
Check outcomes have ID, status (`pass`, `fail`, `skip`, `unknown`), executed count,
evidence references, and revision. A recorded pass needs a positive executed
count and nonempty evidence. Completion requires each mandatory check to pass on
the known current revision with at least one concrete evidence reference. IDs
outside the task contract are invalid. Finding IDs persist across attempts. A
finding stays open at its highest unresolved severity until an explicit
resolution on a known revision includes at least one concrete reference. Open
critical, high, or medium findings block completion. Low findings remain visible
for disposition.

A review receipt names the reviewer, explicit independence boolean, reviewed
revision, `pass` or `changes_requested`, and nonempty evidence. Each
`changes_requested` receipt opens a request identified by its attempt ID, even
when independent review is optional. While a request is open, `next` returns
`action: stop`, includes `open_review_changes_requested` in `reasons`, and lists
the original IDs in chronological order in `open_review_attempt_ids`.

Append a later attempt with one `review_resolutions` entry per request resolved.
A resolution names the original `attempt_id`, the closing attempt's `revision`,
the reviewer or authorized decision maker in `decided_by`, `decision: "resolved"`,
and nonempty `evidence` linking the actual decision and verified result. An
unknown, future, or already closed reference is invalid. A resolution requires
a known revision and decision maker, and at least one concrete evidence
reference. The field is optional in v1 records. Existing attempts and their
digests stay intact. A nullable review, a general `pass`, and a revision change
leave earlier requests open.

```json
{
  "review_resolutions": [
    {
      "attempt_id": "attempt-2",
      "revision": "revision-3",
      "decided_by": "designated-reviewer",
      "decision": "resolved",
      "evidence": ["task:review-decision-3", "task:revision-3-check"]
    }
  ]
}
```

When required, independent review additionally needs a passing receipt from
a known reviewer distinct from the known attempt author for the latest
revision, with at least one concrete evidence reference. The helper treats
`unknown`, `TODO`, `TBD`, `placeholder`, angle-bracket placeholders and all-zero
revision IDs as placeholders, ignoring surrounding whitespace and case in
placeholder labels. Older attempts can still be read and kept in the history.
Verify the reviewer, authority, independence and primary evidence separately.

`next` derives `continue`, `complete`, or `stop`. Completion requires all mandatory
checks passing on the latest revision, no open material findings or review
requests, empty remaining delta, and the required independent review receipt.
Missing authority stops immediately.
Each attempt records its own usage, not a running total. All attempts contribute
tokens, seconds, tool calls, and cost, including failures.
An unknown value makes that metric's total unknown; unknown seconds stop budget
assessment, and unknown tokens under an explicit token cap stop assessment.
Unknown cost alone does not stop work.
Reaching an attempt, time, or token cap stops even if the latest attempt claims
success; exhaustion never produces false completion. Repeated unchanged nonempty
failure fingerprints stop when neither remaining delta shrinks nor passing check
IDs increase. A changed revision alone is not evidence of progress.

## Run manifests and stability

A run separates `requested` configuration from `observed` configuration. Both
name model, effort, harness, version, entry, tools, and permission. Requested
values are explicit strings (tools is a list); each observed value may be null
when the host did not expose it. A requested model or effort is never silently
copied into observations. Record host observations from raw execution evidence.

Run identity includes invocation ID, trace hash, live boolean, cache-enabled
boolean, source revision and hash, fixtures hash, artifact-name to SHA-256 mapping, case
outcomes, and usage. Here `cache_enabled` concerns answer/verdict replay or reuse
by the evaluation harness. Provider prefix/KV cache usage is a separate observed
metric and must not be described as disabled without host evidence. Fresh model
invocations may still use provider prefix caching. Artifact hashes identify the declared bytes; the helper does
not read or authenticate those artifacts. Usage always includes tokens, seconds,
tool calls, and cost; unknown fields stay null. Define currency and pricing basis
in accompanying evidence before comparing costs.

The required catalog is either a nonempty JSON array of unique case IDs or an
object with `required_ids`. Each run must contain exactly that set, without
replacement, omissions, extras, or duplicates. The helper first checks live
uncached invocations, unique run IDs, invocation IDs and trace hashes, complete
observed configuration, and identical observed config/version, source
revision/hash, and fixtures. Run identity, artifact hashes and every observed
configuration field must be known before calculating repeat sufficiency. A
`null` value or placeholder in an observed field or among observed tool names
makes the input incomparable. An observed empty tool list means the host
reported no tools. Requested settings are recorded separately.

On comparable inputs, the required count is the greater of two and the positive
`--min-repeats` value. Below that count the result is `insufficient` with
`repeats` and `missing_repeats`. At or above that count, `stable` means every
required case passes in every run. A failed case gives `unstable`.

Results include each case's pass rate, adjacent pass/fail flips, and whether all
repeats passed. Only positive executed passing outcomes bound to the run
source revision with a concrete evidence reference count as passes. Stale,
skipped or unknown cases count as unsuccessful. With zero runs the pass rate is
`null`. Totals include failed runs.
Accepted runs pass all required cases. Cost per accepted run is total cost across
all repeats divided by accepted runs. It is null if any cost is unknown or no run
was accepted. Other
metric totals independently remain null when any contributing value is unknown.
This is a comparison of supplied records, not proof that live invocations ran.

### Migrating a stability command from 0.6.0

Older scripts may treat exit 0 as a successful evaluation and read only stdout.
Handle exit 1 as a valid report whose status is `unstable` or `insufficient`.
For example, a shell script can preserve the CLI result for its caller:

```sh
code=0
report=$(python3 -B "$AEK" work stability --required cases.json --min-repeats 3 runs.json) || code=$?
case "$code" in
  0|1) printf '%s\n' "$report" | python3 -c 'import json, sys; print(json.load(sys.stdin)["status"])' ;;
  *) printf '%s\n' "$report" >&2 ;;
esac
exit "$code"
```

To adopt the stricter review assessment, keep prior v1 history and append
resolution receipts when they are actually available. A prior `complete` on a
history with an open request is reassessed by the newer pinned helper.

## Delegation and modernization

A delegation profile specifies script/agent method, explicit portable model and
effort strings, brief, scope, seconds/token budget, escalation rule, required
capabilities, and available capabilities. Core defaults do not pin provider model
IDs. `validate` assesses `ready` only when required capabilities are available.
Pure mechanics prefers a script: an agent profile marked `pure_mechanics: true`
is not ready until its method is changed to script. The helper never launches
the script or agent or discovers host capabilities on its own.

A modernization record identifies the pilot, baseline and candidate revisions,
input hash, baseline evidence, approved differences, exact required parity IDs,
actual parity checks, rollback instructions and verification boolean, and named
checkpoints with approval booleans and evidence. Readiness requires every parity
check to pass on the candidate revision, exact nonempty case coverage, approved
checkpoints with evidence, and verified rollback. Placeholder values such as
`TODO`, `TBD`, `unknown`, angle-bracket values, or the all-zero placeholder hash
cannot satisfy readiness. Empty parity catalogs and zero-execution passing checks
are invalid. Baseline evidence, approvals, and rollback verification must refer
to real results; structural acceptance does not independently prove them.

All assessments carry the same limitation: **record validation is not
authentication**. Inspect raw artifacts, instruction authority, actual host
configuration, execution identity, and independent review separately. Schema
acceptance is not behavioral validation, host runtime validation, or catalog
publication approval.
