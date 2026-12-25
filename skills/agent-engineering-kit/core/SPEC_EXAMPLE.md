# Tab-separated order export specification

**Document metadata**

| Field | Value |
| --- | --- |
| Template version | 1 |
| Specification version and date | 1.0 · 2026-01-01 |
| Status | In review |
| Readers | Export implementer and reviewer |
| Sources | Synthetic brief in the next section. This example describes an invented application. |

The status is recorded at presentation. Subsequent owner decisions belong in the
existing conversation or task under the [file identity rules](WORKFLOW.md#feature-approval-check).

## 1. Goal and scope

An operator can export order identifiers and quantities as tab-separated text
from the existing export command. The change covers a new output format for
that command. Changes to stored orders and the existing output are out of scope.

## 2. Current behavior

The example brief describes `orders export` as a command that writes CSV to
standard output. It preserves input row order and returns exit status `0` when
the export succeeds. Automation uses the existing CSV output.

## 3. Required behavior

### R1

- **Conditions** — The order fixture contains `A101` with quantity `2` and
  `A102` with quantity `5`, in that order.
- **Action** — Run `orders export --format tsv`.
- **Observable result** — Exit status is `0`. Standard output contains the
  `order_id` and `quantity` header and one row per order in the fixture order.
  Tabs separate the columns.

### R2

- **Conditions** — The same valid fixture is available.
- **Action** — Run `orders export` without specifying a format.
- **Observable result** — The command emits the existing CSV bytes and returns
  exit status `0`.

### R3

- **Conditions** — One order lacks a quantity, either the first order
  or a later one.
- **Action** — Run `orders export --format tsv`.
- **Observable result** — Exit status is `2`. Standard error describes the
  missing quantity and identifies the affected order. Standard output is empty.

## 4. Contracts and constraints

The TSV stream uses UTF-8 and a line feed at the end of each row. In this
example, order IDs contain letters and digits, and quantities are integers.
The command validates all rows before writing TSV to standard output.

## 5. Impact and risks

The export command gains a format option. Existing automation continues to
receive CSV by default. Validating the whole TSV input before writing protects
consumers that would otherwise accept a partial export.

## 6. Acceptance criteria

| Requirement ID | Verification | Expected result |
| --- | --- | --- |
| [R1](#r1) | Run the TSV command on the valid fixture. Compare raw output bytes and exit status. | `order_id\tquantity\nA101\t2\nA102\t5\n`, status `0`. The escaped separators denote single tab and line-feed bytes. |
| [R2](#r2) | Run the command without a format option on the valid fixture. Compare stdout with the CSV output captured on the same input before the change. | Exact baseline bytes and status `0`. |
| [R3](#r3) | Run the TSV command with only `A101`, missing its quantity. | Empty stdout, a diagnostic identifying `A101` and the missing quantity on stderr, and status `2`. |
| [R3](#r3) | Run the TSV command with `A101` (quantity `2`) followed by `A102` with no quantity. | Zero bytes on stdout, including no header or `A101` row. The diagnostic on stderr identifies `A102` and the missing quantity. Exit status is `2`. |

## 7. Decisions and open questions

The example brief specifies TSV as opt-in and preserves CSV by default. It
contains no open product decision for the stated scope.
