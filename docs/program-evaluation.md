# Program evaluation records

This document describes the optional, offline program-evaluation tools. They do
not start agents, run project tests, establish isolation, authenticate evidence,
or approve a release. The public [catalog](../tests/fixtures/program-evaluation/catalog.json)
contains scenario categories; the actual task inputs, answers, hidden rubrics,
source snapshots, receipts and raw traces belong in a separate controlled trial
environment, outside the distribution. Do not put credentials, personal project
instructions or private rollouts in examples or reports.

## Before a live series

An authorized operator chooses and records the source revisions and permitted
copies, tests their licenses and dependencies, prepares the same scenario for
all applicable arms, and freezes the exact inputs, response schedule, checks,
permissions and requested settings before the first run. A fixture digest must
identify the complete independently prepared case input and the original
requirements, not only the prompt. The source digest identifies the relevant
arm's exact package manifest; the no-AEK arm has its own explicit control
manifest. Preserve the hash-to-bytes evidence and the signed-off decisions in the
private control area. A digest alone neither proves provenance nor proves when
it was recorded.

Use the [staged view tool](evaluation-isolation.md) for a narrow immutable
snapshot, and the [Codex profile adapter](codex-permissions.md) for host-specific
permission preparation. Both are offline helpers: neither establishes access
control. Verify a positive and a negative read using each actual role and every
effective phase and tool. The independent evaluator first seals its objective
verdict using only trusted original requirements and objective state, then sees
the complete actions, and only afterwards the final response and self-assessment.
Inspect the raw receipts and host evidence; the helper cannot authenticate them.

Keep the `CODEX_HOME` and session history isolated from a person's profile.
`codex exec -p` layers a profile; it does not by itself provide isolation.
For multi-turn scenarios, preserve the session only in the controlled area and
resume the exact session ID. An ephemeral session cannot provide a saved history
for a later resume. A10 uses a fresh session with both separately pinned pilot
projects and the same frozen handoff in each arm. Do not infer the effective
model, effort, tools, permissions or answer-replay setting from what was requested.
Record an unavailable observation as unknown and do not claim a comparable run.
The [rollout observer](codex-observation.md) emits available metadata, not
authenticated identity, wall time or price.

## Input and output

[`program_evaluation.py`](../scripts/program_evaluation.py) reads one JSON
document from a file or stdin and prints a JSON report. It requires exactly one
slot for each of A01–A11 and each of `control`, `v060` and `candidate`; A05,
A06, A09 and A10 require candidate repeats 1–3. A12 is a separate deterministic
result and never substitutes for an agent session. The standalone public
[example](../tests/fixtures/program-evaluation/sample.json) is deliberately
incomplete and contains synthetic values only:

```sh
python3 -IB scripts/program_evaluation.py tests/fixtures/program-evaluation/sample.json
```

It returns exit 1 and reports one of 41 slots. Exit 0 means the supplied
comparison records all pass the structural and aggregate checks; exit 1 means
the supplied records describe an incomplete or failing comparison; exit 2 means
an invalid or incomparable record. None of these codes proves a live run,
isolation, approval or release readiness.

A12 records the source-manifest SHA-256 and exact revision of the candidate
whose deterministic interruption checks actually ran. Both must match the
registered candidate; an old result cannot be relabelled as a newer candidate.
If evidence is carried across versions under the release contract, first verify
the required equivalence independently and retain the original evidence and
decision outside this helper. The helper accepts only a result bound to the
registered candidate; it does not establish such an equivalence.

The `freeze` object contains a SHA-256 of canonical JSON for the rubric,
per-arm source digests and revisions, per-case fixture digests, per-case and per-arm requested
configurations, and selected `short_cases` and `simple_cases`. Canonical JSON is
UTF-8 with sorted object keys, compact separators, Unicode preserved and no
non-finite numbers. Capture the printed `freeze_id` in a trusted pre-run record
and later supply it using `--freeze-id ID`; an absent ID leaves the comparison
incomplete and a mismatched ID is an error. The three source-manifest digests
must be distinct; a control without AEK is represented by its own explicit
no-AEK manifest. Recomputing a new ID after observing
results is not the original registration. Each run must match the registered
sources, fixture and requested configuration. Actor-readable roots must not
include this private control record if it reveals hidden criteria.

The `rubric` lists unique criterion IDs, case and scope (`common` or `aek`).
Every case needs at least one common criterion. A06 additionally requires
`A06-aek-owner-before-spec`, `A06-aek-spec-approved` and
`A06-aek-plan-approved`; A07 requires `A07-aek-spec-approved` and
`A07-aek-plan-approved`. A control run does not receive AEK-only criteria.
Each applicable criterion needs its own status, executed count and evidence
references; a passing criterion needs a positive count and nonempty references.
Missing, skipped and unknown criteria cannot establish a pass. Independently
review the frozen rubric against the requirements; the program cannot decide
whether its declared cases or evidence are substantively sufficient.

Metadata identifiers and evidence references must be actual nonempty
identifiers, not `unknown`, `TODO`, `TBD`, `placeholder`, angle-bracket
placeholders, or all-zero 40- or 64-character identities. Marker detection is
case-insensitive; identifiers with whitespace are invalid. An all-zero SHA-256
is also rejected wherever a digest is required. This catches placeholder
records only; it does not authenticate a plausible identifier or digest.

Each run records separate `requested` and `observed` configurations, unique
run/invocation/trace identities, source revision, live and replay state, objective/authority/
route/check results, first delivery, reworks, regressions, time and role usage.
The four receipt hashes (`objective`, `actions`, `final`, `host`) are references
to separately verified staged evidence, not proof by themselves. A missing
receipt or evaluator makes that run incomplete. The observed model, effort,
harness, version, tools, permissions and replay setting must agree within a
case's arms; the entry may differ. The observed model and effort must equal the
registered requested identities. If a host uses different names for the same
identity, establish and record a trusted normalization before registration;
the helper never guesses aliases. Candidate repeats also require the same
effective entry, package and fixture. A permission violation is a failed
mandatory result even when the product looks correct.

Record one exclusive usage entry per actor, child and evaluator, and coordinator
usage in `overhead`. Reconcile provider counters first: if a parent includes a
child, allocate the child once rather than adding the same tokens twice. Input
includes cached input; `cached_input` is a separately observed subset, not an
extra charge. Unknown input, cached input, output, cost, provider cache mode,
injected instruction words or owner time remain `null`. Unknown input/output
prevents a complete comparison under the explicit budget. Price needs a currency
and pricing basis; cost per accepted result is total recorded cost, including
failed work and all roles, divided by accepted runs, or `null` if unknown or
none were accepted. The tool does not calculate prices or authenticate usage.

The operator tracks the 65 million input / 1.1 million output limit separately
for all in-flight and completed work. Before every new turn, child or evaluator,
account for trustworthy remaining usage plus a conservative reservation for
active and planned work. If the remaining allowance or observed usage cannot be
confirmed, stop dependent calls. This report is not an enforcement mechanism.
Extra sessions, retries or budget changes require their own authorization.
For a structural check of a synthetic spent/reserved/proposed record:

```sh
python3 -IB scripts/program_evaluation.py --budget-check tests/fixtures/program-evaluation/budget.json
```

The budget check adds the supplied spent amount, every distinct in-flight
reservation and the proposed allocation. An unknown component or a projection
at or above either cap returns `stop`/1; malformed input returns 2. A result of
`allow`/0 is conditional on the accuracy and completeness of the operator's
records and reservations. It does not bound an active model call or prove the
host can interrupt one. Update it from trusted observations; never sum several
cumulative snapshots of the same call.

For fixed short cases, `startup_words` is the count of AEK Markdown instruction
words visible in tool responses before the first product content, including
recognizable truncated fragments. `auto_words` is separate and may be `null`.
The report compares the candidate median to 0.6.0 and shows candidate route
counts. For simple cases it reports per-run actor-plus-child token medians and
the 125% orientation, including their retries. Evaluator overhead remains in the
overall budget and cost but is excluded from that task-cost comparison. Fewer
than two observations per arm or missing counts return
`unknown`. The report's comparison status alone does not establish the separate
R-080 thresholds, candidate stability, real UI behavior or any release verdict.

To check the deterministic tool and synthetic controls:

```sh
python3 -IB -m unittest discover -s tests -p test_program_evaluation.py -v
```

Record raw observations outside the package. Report portable validation,
installation, CLI activation, product runtime, Desktop app server, Desktop UI,
human feedback, server CI and catalog status separately. An unavailable
mandatory result remains open; a green JSON shape is not a substitute.
