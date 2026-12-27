# Tab-separated order export specification

**Document metadata**

| Field | Value |
| --- | --- |
| Template version | 1 |
| Specification version and date | 1.1 · 2026-01-02 |
| Status | In review |
| Readers | Export operator, adapter maintainers, implementer and reviewer |
| Sources | [Discovery and owner interview](DOCUMENTATION.md#worked-interview) for a fictional export command |

## 1. Goal and scope

An operator needs a complete file of tab-separated values (TSV) in input
order for manual use. The warehouse and delivery service need identical
copies. If a quantity is missing, the TSV export must fail before writing
even a header. The scheduled job keeps its default comma-separated values
(CSV). Stored orders and spreadsheet imports stay outside this change.

## 2. Current behavior

The scheduled job runs `orders export` without options. The command writes
CSV rows to standard output as it reads them, preserves input order and
exits with status `0` on success. The [inspection](DOCUMENTATION.md#worked-interview)
found two adapters that can send files. The command only supports CSV.

## 3. Required behavior

The operator selects TSV explicitly so the scheduled job keeps its CSV
without changing the invocation. The command checks every order for a
quantity before writing the header. Otherwise a late error could leave
a file that looks complete. Even a header alone could pass for an empty batch.

Each adapter sends the same successful export unchanged. Checking the file
and the receipt at each destination catches changes that a receipt alone
would miss. See the [complete cases](#6-acceptance-criteria).

### R1

With a quantity on every order, `orders export --format tsv` writes the
header and one row per order in input order to standard output and exits
with status `0`.

### R2

For the same valid input, `orders export` without options emits the original
CSV bytes and exits with status `0`.

### R3

If any order lacks a quantity, the TSV command leaves standard output
empty, identifies the order and the missing quantity on standard error
and exits with status `2`. Correcting the quantity allows a retry under
[R1](#r1).

### R4

When the warehouse adapter sends a successful TSV export, the warehouse
receives the exact file and confirms receipt.

### R5

When the delivery adapter sends a successful TSV export, the delivery
service receives the exact file and confirms receipt independently.

## 4. Contracts and constraints

The TSV stream uses UTF-8. Its columns are `order_id` and `quantity` in that
order, separated by one tab. A line feed terminates every row, including the
header and the last row. Order IDs contain letters and digits. Quantities are
integers. The command owns validation.

An older guide mentions a sales spreadsheet. Its data source is unknown.
[R2](#r2) covers the command's CSV output and exit status.

## 5. Impact and risks

Sorting could put the operator's rows out of step with the source orders.
Skipping a row could hide a missing order. Changing the default format
could break the scheduled job even when TSV works. Rebuilding rows in an
adapter could change line endings while leaving every value intact.

## 6. Acceptance criteria

**Inputs and access.** The operator needs permission to export test orders.
The reviewer needs read access to the command's implementation. Use these
order IDs and integer quantities in the order shown. The pair is
`A101 × 2`, `A102 × 5`. The triple is `A102 × 5`, `A101 × 2`, `A103 × 3`.
Capture standard output (`stdout`) and standard error (`stderr`) separately
and record the exit status.

**Default CSV · [R2](#r2).** Before any edits, run `orders export` without options
on each valid batch. Save the original CSV bytes from stdout for each input.
After the change, repeat both runs. Each must match its own baseline byte
for byte. Expect status `0` on every run.

**Valid TSV · [R1](#r1).** Run `orders export --format tsv` on each batch.
Expect status `0` and the exact UTF-8 bytes below. Each `\t` denotes one
tab and each `\n` one line feed (LF), including the final LF.

| Input | Exact stdout |
| --- | --- |
| Pair | `order_id\tquantity\nA101\t2\nA102\t5\n` |
| Triple | `order_id\tquantity\nA102\t5\nA101\t2\nA103\t3\n` |

**Missing quantity · [R3](#r3).** Inspect the TSV path for validation of the
whole batch before the first write. Run `orders export --format tsv` five
times, leaving only the indicated quantity missing in each run.

1. A single order `A101` with no quantity.
2. The pair with the quantity missing from `A102`.
3. Three fresh copies of the triple, removing the quantity from `A102`,
   `A101` and `A103` in turn.

Each run must return status `2`, write zero bytes to stdout (no header)
and name the affected order ID and the missing quantity on stderr.

**Retry · [R1](#r1).** In the last triple, restore the quantity of `A103` to `3`.
Rerun the TSV command. Expect the exact triple output above and status `0`.

**Receipt at each destination.** Use accounts allowed to send test files
and inspect them at the receiver. In each independent case, send the
verified TSV output for the triple through the indicated adapter. At the
destination, compare the received file byte for byte with that output
and obtain confirmation of receipt for the same file.

| Available test environment | Action | Acceptance |
| --- | --- | --- |
| Warehouse only · [R4](#r4) | Send through the warehouse adapter. | Accept the warehouse after both checks. Delivery stays open. |
| Delivery only · [R5](#r5) | Repeat through the delivery adapter. | Accept delivery after both checks. The warehouse stays open. |

After integration, export the triple again and verify its exact TSV output.
Repeat the file and receipt checks at both destinations. Recheck default
CSV for both batches against the original bytes.

## 7. Decisions and open questions

The [owner's answers](DOCUMENTATION.md#worked-interview) preserve the export
rules from 1.0 (R1–R3) and add separate receipt requirements (R4 and R5).
At presentation, no product question blocks approval. The delivery test
environment is offline, so its receipt check remains open.
The [worked plan](WORKFLOW.md#worked-plan) shows the work after approval.
