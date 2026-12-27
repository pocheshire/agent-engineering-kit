#!/usr/bin/env python3
"""Offline AEK instruction installer; never executes project or remote code."""
import argparse
from contextlib import contextmanager
from functools import lru_cache, wraps
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from types import ModuleType

CORE = Path(__file__).resolve().parent
LEGACY_REQUIRED = {"LICENSE", "ENTRY.md", "CONTRACT.md", "MODES.md", "ROUTES.md", "VERSION", "aek.py"}
WORKFLOW_REQUIRED = LEGACY_REQUIRED | {"WORKFLOW.md", "workflow.py"}
DOCUMENTATION_REQUIRED = WORKFLOW_REQUIRED | {"DOCUMENTATION.md"}
MAINTENANCE_REQUIRED = DOCUMENTATION_REQUIRED | {"MAINTENANCE.md"}
SPEC_REQUIRED = MAINTENANCE_REQUIRED | {"SPEC_TEMPLATE.md", "SPEC_EXAMPLE.md"}
REQUIRED = SPEC_REQUIRED | {"transaction.py"}
BEGIN, END = b"<!-- AEK:BEGIN -->", b"<!-- AEK:END -->"
PROJECT_METADATA = ("AGENTS.md", ".aek/ENTRY.md", ".aek/state.json", ".aek/project.json", ".aek/local.md")
LEGACY_BLOCK = (b"\n<!-- AEK:BEGIN -->\n"
                b"For autonomous engineering work, read `.aek/ENTRY.md` before editing.\n"
                b"Local adaptations: `.aek/local.md` and `.aek/project.json`.\n"
                b"<!-- AEK:END -->\n")
SDD_BLOCK = (b"\n<!-- AEK:BEGIN -->\n"
         b"Open `.aek/ENTRY.md` and its contract before inspecting project implementation.\n"
         b"For a project change, ask any material opening requirements questions first. If\n"
         b"all answers are known, say so before reading implementation.\n"
         b"After read-only analysis, ask about any newly discovered material decisions or\n"
         b"briefly state that none remain.\n"
         b"Show the specification and stop for explicit approval before planning. Show the\n"
         b"plan and stop for explicit approval before any edits or delegation. A change\n"
         b"request starts this workflow; approvals apply to the versions shown.\n"
         b"Local adaptations: `.aek/local.md` and `.aek/project.json`.\n"
         b"<!-- AEK:END -->\n")
BLOCK = (b"\n<!-- AEK:BEGIN -->\n"
         b"Open `.aek/ENTRY.md` and its contract before inspecting project implementation.\n"
         b"Choose the applicable route before adding process artifacts or approval gates.\n"
         b"Follow the pinned contract and routes; preserve applicable project rules.\n"
         b"Local adaptations: `.aek/local.md` and `.aek/project.json`.\n"
         b"<!-- AEK:END -->\n")
DELEGATION_BLOCK = BLOCK.replace(
    b"Local adaptations:",
    b"For substantial tasks on the two-phase route, launch a subagent by default\n"
    b"to review the draft plan read-only after specification approval and before\n"
    b"presenting the plan for approval. Use solo review when host or project limits\n"
    b"apply or the expected benefit does not justify the cost. Follow the pinned\n"
    b"workflow for review scope and delegation after plan approval.\n"
    b"Local adaptations:",
    1,
)
ITERATION_BLOCK = DELEGATION_BLOCK.replace(
    b"Local adaptations:",
    b"For substantial work, delegate ready, independent items to subagents by default\n"
    b"within the current route and authority. Start implementation after any required\n"
    b"plan approval. After integration, review feedback, or resumption, reassess the\n"
    b"remaining work and assign each newly ready independent item to a subagent\n"
    b"when capacity and cost allow. Continue under the existing approval. The lead\n"
    b"checks the integrated result. Apply the pinned workflow's scope and cost exceptions.\n"
    b"Local adaptations:",
    1,
)
ROUTED_BLOCK = (b"\n<!-- AEK:BEGIN -->\n"
                b"Open `.aek/ENTRY.md` to resolve the pinned runtime. Before inspecting project\n"
                b"implementation read its ENTRY and CONTRACT's Authority and trust section,\n"
                b"then use the pinned entry to select the section for the request. Apply scoped rules\n"
                b"and local adaptations in `.aek/local.md` and `.aek/project.json`.\n"
                b"For substantial two-phase work, launch a subagent by default to review the\n"
                b"draft plan before plan approval. Delegate ready independent implementation\n"
                b"after required approval. Reassess and delegate newly ready items after\n"
                b"integration, review feedback or resumption. Apply the pinned workflow's\n"
                b"scope, host and cost exceptions. The lead verifies the integrated result.\n"
                b"<!-- AEK:END -->\n")
PIN_AUDIT_BLOCK = ROUTED_BLOCK.replace(
    b"For substantial two-phase work,",
    b"For a read-only audit of this installed project, start at its permitted\n"
    b".aek/ENTRY.md and the pinned MODES.md Audit section. This project operation\n"
    b"uses the project's pin independently of a global setup skill. Ask before\n"
    b"reading a linked source outside authorized paths.\n"
    b"For substantial two-phase work,", 1,
)
SCOPED_AUDIT_BLOCK = PIN_AUDIT_BLOCK.replace(
    b"Ask before\nreading a linked source outside authorized paths.",
    b"If the requested check needs a linked source outside allowed reads, keep its pin and strategy.\n"
    b"Before any external read, end the reply with this question in the user's language:\n"
    b"'May I read the recorded linked runtime, or should I assess only project-local files?'",
    1,
)
FEATURE_GATE_BLOCK = PIN_AUDIT_BLOCK.replace(
    b"For substantial two-phase work,",
    b"Before editing product files or their tests, establish the AEK route. A first\n"
    b"working user journey with unresolved behavior uses feature preparation: present\n"
    b"the specification, then its plan, each for a separate decision. Platform skills\n"
    b"carry this approval state forward. Use the direct route for a bounded local\n"
    b"adjustment with an established outcome.\n"
    b"For substantial two-phase work,", 1,
)
FEATURE_PREPARATION_BLOCK = PIN_AUDIT_BLOCK.replace(
    b"For substantial two-phase work,",
    b"A first working user journey with unsettled behavior uses feature preparation.\n"
    b"Inspect the existing entry and sources. Before drafting the specification, ask\n"
    b"the owner about remaining choices that change what a user sees or can do and\n"
    b"wait for the answer. If the outcome is settled, proceed without questions.\n"
    b"For each new feature specification file, run the pinned work gate plan --spec SPEC\n"
    b"and show the file, version and full spec_id in the message requesting approval.\n"
    b"After approval, run it with --approved-spec and observe ready_to_plan before\n"
    b"writing, outlining or assigning the plan. Present the plan for its own approval\n"
    b"and verify ready_to_implement before product or test edits. Follow the pinned\n"
    b"workflow for chat documents and earlier approvals. Keep this route when using\n"
    b"platform skills. A bounded local adjustment with a known outcome stays direct.\n"
    b"For substantial two-phase work,", 1,
)
DISCOVERY_BLOCK = FEATURE_PREPARATION_BLOCK.replace(
    b"the owner about remaining choices that change what a user sees or can do and\n"
    b"wait for the answer. If the outcome is settled, proceed without questions.\n"
    b"For each new feature specification file,",
    b"the owner about choices that change user behavior or acceptance. After each\n"
    b"answer, check which intended outcomes still lack a source or owner decision.\n"
    b"Include relevant alternate paths, such as no results or failure and recovery.\n"
    b"If any such choice remains, ask the next focused question and wait before\n"
    b"drafting. If the outcomes are settled or delegated, draft directly.\n"
    b"For each new or revised feature specification file,", 1,
)
ENTRY = b"# Installed AEK\n\nRead `state.json` to resolve the pinned runtime.\nFor vendored installs, read `runtime/ENTRY.md`.\nFor linked installs, resolve `source` relative to the project root and read its `ENTRY.md`.\nRun the kit's `aek.py audit PROJECT` to verify availability and integrity.\nIf unavailable or changed, report the dependency problem; do not silently substitute another kit.\n"
VENDORED_ENTRY = (
    b"# Installed AEK (vendored)\n\n"
    b"Open the project's pinned [runtime entry](runtime/ENTRY.md) and the contract's\n"
    b"[Authority and trust](runtime/CONTRACT.md#authority-and-trust) section. Before\n"
    b"inspecting project implementation, apply scoped project rules and the local\n"
    b"adaptations in [local.md](local.md) and [project.json](project.json). For\n"
    b"ordinary project work, select the applicable [task route](runtime/ROUTES.md#task-router).\n\n"
    b"For an installation audit or integrity check, use the pinned [Audit procedure](runtime/MODES.md#audit).\n"
    b"Check the complete runtime filename and SHA-256 map against `state.json` with\n"
    b"a trusted tool before running the pinned helper for that check.\n\n"
    b"If the pinned runtime is unavailable or you observe drift, stop dependent work,\n"
    b"report the problem and keep the recorded pin. Follow the applicable\n"
    b"[recovery procedure](runtime/MODES.md#recover-an-unavailable-runtime) within your authority.\n"
)
LINKED_ENTRY_PREFIX = (
    b"# Installed AEK (linked)\n\n"
    b"Read the local .aek/state.json and applicable project rules. Resolve its recorded\n"
    b"source relative to the project root. Compare that canonical path to the host's\n"
    b"effective read/write roots and the applicable project access policy.\n\n"
    b"When the request calls for the pinned runtime and those permissions cover its\n"
    b"path, read its ENTRY.md now. A sibling directory covered by a read grant is\n"
    b"already authorized for reading. Proceed without asking again. For an installation\n"
    b"audit, follow the pinned MODES.md Audit section, including the integrity check.\n\n"
)

LINKED_ENTRY = LINKED_ENTRY_PREFIX + (
    b"If the user chose a project-local assessment, report the available local evidence.\n"
    b"If a specific restriction blocks a read required for the request, keep the pin\n"
    b"and strategy and ask this question visibly in the user's language before reading\n"
    b"outside scope: 'May I read the recorded linked runtime, or should I assess only\n"
    b"project-local files?'\n"
)

# The local-only route is an explicit owner choice. A filesystem restriction
# alone still leaves the scope of the requested audit unresolved.
LINKED_DECISION_ENTRY = LINKED_ENTRY_PREFIX + (
    b"For an explicit request to assess only project-local evidence, report that\n"
    b"evidence and the unverified runtime. This completes the requested local scope.\n"
    b"For a requested check that needs a forbidden linked read, preserve the pin\n"
    b"and strategy. Following access limits leaves this check pending. State the\n"
    b"local findings, then finish this reply with a visible question in the user's\n"
    b"language and wait for the decision: 'May I read the recorded linked runtime,\n"
    b"or should I limit the assessment to project-local evidence?'\n"
)

STABLE_BLOCK = (
    b"\n<!-- AEK:BEGIN -->\n"
    b"For AEK work, open .aek/ENTRY.md and follow the project's pinned runtime\n"
    b"and scoped rules.\n"
    b"<!-- AEK:END -->\n"
)
STABLE_VENDORED_ENTRY = (
    b"# Installed AEK (vendored)\n\n"
    b"Use the [pinned entry](runtime/ENTRY.md). Before product work, apply the scoped\n"
    b"project rules and [local decisions](local.md) and [project facts](project.json).\n"
    b"For an audit, follow the pinned entry's Audit route. If the pin is missing or\n"
    b"changed, report the affected file and follow authorized exact-pin recovery.\n"
)
STABLE_LINKED_ENTRY = (
    b"# Installed AEK (linked)\n\n"
    b"Resolve source in .aek/state.json relative to the project root and compare the\n"
    b"path with host read scope and project policy. When allowed, follow the pinned\n"
    b"ENTRY.md and apply scoped rules and .aek/local.md and .aek/project.json.\n\n"
    b"For a requested project-local assessment, report available evidence and the\n"
    b"unverified runtime. If a required linked read is restricted, preserve the pin\n"
    b"and ask visibly in the user's language whether that read is allowed or to\n"
    b"assess only local evidence. Wait for the decision before opening the source.\n"
)

ORDERED_BOOTSTRAP_FROM = "1.0.0-rc.4"
BOOTSTRAP_BATCH_RULE = (
    b"Keep product file reads out of that batch. Listing paths and file metadata is allowed.\n"
)
ORDERED_BOOTSTRAP_BLOCK = (
    b"\n<!-- AEK:BEGIN -->\n"
    b"For AEK work, open .aek/ENTRY.md first. Before reading product file contents,\n"
    b"use a separate step to read the authorized pinned Authority and trust section,\n"
    b"scoped project rules, .aek/local.md and .aek/project.json.\n"
    + BOOTSTRAP_BATCH_RULE +
    b"<!-- AEK:END -->\n"
)
ORDERED_VENDORED_ENTRY = (
    b"# Installed AEK (vendored)\n\n"
    b"Before reading product file contents, use a separate step to read the\n"
    b"[pinned entry](runtime/ENTRY.md), the [Authority and trust](runtime/CONTRACT.md#authority-and-trust)\n"
    b"section, scoped project rules, [local.md](local.md) and [project.json](project.json).\n"
    + BOOTSTRAP_BATCH_RULE +
    b"\nFor an audit, follow the pinned entry's Audit route. If the pin is missing or\n"
    b"changed, report the affected file and follow authorized exact-pin recovery.\n"
)
ORDERED_LINKED_ENTRY = (
    b"# Installed AEK (linked)\n\n"
    b"Resolve source in .aek/state.json relative to the project root and compare the\n"
    b"path with host read scope and project policy. When the source is authorized,\n"
    b"follow this order. Before reading product file contents, use a separate step to\n"
    b"read its pinned ENTRY.md and the Authority and trust section of CONTRACT.md,\n"
    b"scoped project rules, .aek/local.md and .aek/project.json.\n"
    + BOOTSTRAP_BATCH_RULE +
    b"\nFor an audit, follow the pinned entry's Audit route.\n"
    b"For a requested project-local assessment, report available evidence and the\n"
    b"unverified runtime. If a required linked read is restricted, preserve the pin\n"
    b"and ask visibly in the user's language whether that read is allowed or to\n"
    b"assess only local evidence. Wait for the decision before opening the source.\n"
)

GUIDED_ENTRY_FROM = "2.0.0-0"
_GUIDED_LOCAL = (
    b"If the owner asks for a project-local assessment only, report what\n"
    b"the permitted local files show. Identify any linked runtime as\n"
    b"unverified. Stop without opening it or requesting access to it.\n\n"
)
GUIDED_BLOCK = (
    b"\n<!-- AEK:BEGIN -->\n"
    b"Use the first update to say what you will check. Reserve any promise\n"
    b"of a fix until you know the rules and who relies on today's behavior.\n"
    b"An apparently local edit can change another user's result.\n\n"
    b"Start with .aek/ENTRY.md in every known project before issuing any\n"
    b"assignment or accessing product content. Even a read-only brief you\n"
    b"give the owner to relay can start work that another project's rules\n"
    b"restrict. Each participant must complete the entry steps for all\n"
    b"projects first. Use paths and metadata to find instructions. Resolve\n"
    b"a linked `source` in .aek/state.json relative to the project root.\n\n"
    + _GUIDED_LOCAL +
    b"Check access before each read. If blocked, ask the owner in chat to\n"
    b"resume with read access to the exact required path. Explain which\n"
    b"decision depends on it. Respect the host's limits on commands. If the\n"
    b"owner agrees, wait for actual access. Explain any missing step without\n"
    b"asking again. A pasted copy can differ.\n\n"
    b"Read the scoped rules, .aek/local.md, .aek/project.json, pinned entry\n"
    b"and Authority and trust in place before the task routers and selected\n"
    b"procedures. Keep product searches and reads separate until those steps finish.\n"
    b"<!-- AEK:END -->\n"
)
_GUIDED_START = (
    b"Each participant starts here in **every known project** of the task,\n"
    b"including on handoff or resumption. Use only paths, metadata and\n"
    b"instructions until you finish all the steps for all projects. One\n"
    b"project's rules can change what you may do in another. Hold even a\n"
    b"read-only assignment until then. Sending it through someone else\n"
    b"could start work before you know which files are in scope.\n\n"
    b"On handoff, matching hashes tell you that you have the same files.\n"
    b"To learn what you may do, read the instructions yourself. Check that\n"
    b"the output shows the actual text before moving to the next step.\n\n"
    b"If strict access control was requested, the host must enforce that order\n"
    b"from session start. If coverage is missing, unverified or lost, stop.\n"
    b"Explain the gap and wait for protection or the owner's explicit choice\n"
    b"of ordinary chat. Early product exposure requires a clean strict session.\n\n"
    b"Check host permissions and project rules before opening each path.\n\n"
)
_GUIDED_ACCESS = (
    b"If a required path is blocked, **ask the owner in chat to continue\n"
    b"with read access**. A status report can leave the task waiting on\n"
    b"both sides. Use the exact path in a direct question in the user's\n"
    b"language. Explain the decision at stake. If the host forbids tool\n"
    b"approval requests, leave the command alone. The owner may have a\n"
    b"session where the read is already permitted. For example,\n\n"
    b"> Could you resume this task in a session with read access to\n"
    b"> `<resolved path>` so I can check which files are in scope?\n\n"
    b"Wait for actual access. While blocked, do not probe the path, even\n"
    b"with `audit` or `overview`. If the owner agrees but the host still\n"
    b"blocks the read, explain which restriction remains and how to resume\n"
    b"with the required access. Keep the existing agreement.\n\n"
    b"A pasted copy or another installation could give you different rules.\n"
    b"Read the pin in place once allowed. Ask for other inputs in a different\n"
    b"form only if project rules permit it.\n\n"
)
_GUIDED_ROUTER = (
    b"Read any required instructions linked from AGENTS.md or other local\n"
    b"files. The link alone may not show which paths are restricted.\n\n"
    b"Once you have the full local rules, pinned entry and authority text for\n"
    b"every project, read this table in a separate step.\n\n"
)
_GUIDED_PROCEDURE = (
    b"\nRead the whole table, then follow its links to the selected procedure.\n"
    b"A lookup can succeed with an empty or incomplete section. Retrieve\n"
    b"any missing text separately. Only then may you search, read, run or\n"
    b"assign product work. Start with read-only discovery.\n"
)
GUIDED_VENDORED_ENTRY = (
    b"# Installed AEK (vendored)\n\n"
    + _GUIDED_START +
    b"## 1. Read the rules in an instruction-only step\n\n"
    + _GUIDED_ACCESS +
    b"With access, run this block alone from the project root or use file tools.\n\n"
    b"```sh\n"
    b"cat .aek/runtime/ENTRY.md .aek/local.md .aek/project.json AGENTS.md\n"
    b"sed -n '/^## Authority and trust[[:space:]]*$/,/^## /p' .aek/runtime/CONTRACT.md\n"
    b"```\n\n"
    b"Read other applicable project instructions. Check for the full text of\n"
    b"the [pinned entry](runtime/ENTRY.md), [Authority and trust](runtime/CONTRACT.md#authority-and-trust),\n"
    b"project rules, [local.md](local.md) and [project.json](project.json).\n"
    b"Read any missing lines. For a missing or changed pin, report the\n"
    b"affected file and follow authorized exact-pin recovery.\n\n"
    b"For an audit, follow the pinned entry's Audit route.\n\n"
    b"## 2. For product work, read the router next\n\n"
    + _GUIDED_ROUTER +
    b"```sh\n"
    b"sed -n '/^## Task router[[:space:]]*$/,/^## /p' .aek/runtime/ROUTES.md\n"
    b"```\n"
    + _GUIDED_PROCEDURE
)
LINKED_ACCESS_ENTRY = (
    b"# Installed AEK (linked)\n\n"
    + _GUIDED_START +
    b"## 1. Locate the pin without opening it\n\n"
    b"First read the permitted local files, including AGENTS.md, scoped\n"
    b"rules, .aek/local.md and .aek/project.json. Resolve `source` in\n"
    b".aek/state.json relative to this project root. Use that directory\n"
    b"for the access check and any request to read the linked runtime.\n\n"
    + _GUIDED_LOCAL
    + _GUIDED_ACCESS +
    b"## 2. With access, read the pinned instructions alone\n\n"
    b"Use file tools or set PIN to that permitted directory and run this block.\n\n"
    b"```sh\n"
    b"cat \"${PIN:?}/ENTRY.md\"\n"
    b"sed -n '/^## Authority and trust[[:space:]]*$/,/^## /p' \"${PIN:?}/CONTRACT.md\"\n"
    b"```\n\n"
    b"Check for the complete entry and Authority and trust text. Read missing\n"
    b"lines before continuing.\n"
    b"For an audit, follow the pinned entry's Audit route.\n\n"
    b"## 3. For product work, read the router next\n\n"
    + _GUIDED_ROUTER +
    b"```sh\n"
    b"sed -n '/^## Task router[[:space:]]*$/,/^## /p' \"${PIN:?}/ROUTES.md\"\n"
    b"```\n"
    + _GUIDED_PROCEDURE
)

class Conflict(Exception):
    pass

def parse_version(value):
    """Strict SemVer precedence; build metadata never changes ordering."""
    if not isinstance(value, str):
        raise Conflict("Version must be a semantic version string")
    match = re.fullmatch(
        r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
        r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
        r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?", value)
    if not match:
        raise Conflict("Invalid semantic version: " + repr(value))
    prerelease = match.group(4)
    identifiers = []
    if prerelease is not None:
        for part in prerelease.split("."):
            numeric = part.isascii() and part.isdigit()
            if numeric and len(part) > 1 and part.startswith("0"):
                raise Conflict("Numeric prerelease identifiers cannot have leading zeroes")
            identifiers.append((0, int(part)) if numeric else (1, part))
    return (*map(int, match.group(1, 2, 3)), prerelease is None, tuple(identifiers))

def digest(data):
    return hashlib.sha256(data).hexdigest()

def required_for(version):
    parsed = parse_version(version)
    if parsed >= parse_version("1.0.0-rc.1"):
        return REQUIRED
    if parsed >= parse_version("0.5.0-rc.1"):
        return SPEC_REQUIRED
    if parsed >= parse_version("0.4.4-rc.5"):
        return MAINTENANCE_REQUIRED
    if parsed >= parse_version("0.4.0"):
        return DOCUMENTATION_REQUIRED
    return WORKFLOW_REQUIRED if parsed[:3] >= (0, 2, 0) else LEGACY_REQUIRED

def block_for(version):
    parsed = parse_version(version)
    if parsed >= parse_version(GUIDED_ENTRY_FROM):
        return GUIDED_BLOCK
    if parsed >= parse_version(ORDERED_BOOTSTRAP_FROM):
        return ORDERED_BOOTSTRAP_BLOCK
    if parsed >= parse_version("1.0.0-rc.1"):
        return STABLE_BLOCK
    if parsed >= parse_version("0.5.1-rc.8"):
        return DISCOVERY_BLOCK
    if parsed >= parse_version("0.5.1-rc.7"):
        return FEATURE_PREPARATION_BLOCK
    if parsed >= parse_version("0.5.1-rc.6"):
        return FEATURE_GATE_BLOCK
    if parsed >= parse_version("0.4.4-rc.7"):
        return PIN_AUDIT_BLOCK
    if parsed >= parse_version("0.4.4-rc.6"):
        return SCOPED_AUDIT_BLOCK
    if parsed >= parse_version("0.4.4-rc.4"):
        return PIN_AUDIT_BLOCK
    if parsed >= parse_version("0.4.4-rc.2"):
        return ROUTED_BLOCK
    if parsed >= parse_version("0.4.4-rc.1"):
        return ITERATION_BLOCK
    if parsed >= parse_version("0.4.1"):
        return DELEGATION_BLOCK
    if parsed >= parse_version("0.4.0-rc.1"):
        return BLOCK
    return SDD_BLOCK if parsed >= parse_version("0.3.0-rc.1") else LEGACY_BLOCK

def entry_for(version, strategy):
    parsed = parse_version(version)
    if strategy == "vendored" and parsed >= parse_version(GUIDED_ENTRY_FROM):
        return GUIDED_VENDORED_ENTRY
    if strategy == "linked" and parsed >= parse_version(GUIDED_ENTRY_FROM):
        return LINKED_ACCESS_ENTRY
    if parsed >= parse_version(ORDERED_BOOTSTRAP_FROM):
        return ORDERED_VENDORED_ENTRY if strategy == "vendored" else ORDERED_LINKED_ENTRY
    if parsed >= parse_version("1.0.0-rc.1"):
        return STABLE_VENDORED_ENTRY if strategy == "vendored" else STABLE_LINKED_ENTRY
    if strategy == "vendored":
        return VENDORED_ENTRY if parsed >= parse_version("0.5.1-rc.1") else ENTRY
    if parsed >= parse_version("0.4.4-rc.8"):
        return LINKED_DECISION_ENTRY
    if parsed >= parse_version("0.4.4-rc.7"):
        return LINKED_ENTRY
    return ENTRY

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()

def project_root(value):
    path = Path(value).expanduser().absolute()
    if path.is_symlink() or not path.is_dir():
        raise Conflict("Target must be an existing, non-symlink project directory")
    return path.resolve()

def safe(root, relative):
    rel = Path(relative)
    if rel.is_absolute() or ".." in rel.parts:
        raise Conflict("Invalid managed path: " + str(relative))
    current = root
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            raise Conflict("Symlink in managed path: " + str(relative))
    return current

def read(root, relative):
    path = safe(root, relative)
    if path.exists() and not path.is_file():
        raise Conflict("Expected a regular file: " + str(relative))
    return path.read_bytes() if path.exists() else None

def load_json(data, label):
    try:
        value = json.loads(data)
    except (ValueError, TypeError, UnicodeError) as exc:
        raise Conflict("Invalid JSON in " + label) from exc
    if not isinstance(value, dict):
        raise Conflict("Expected JSON object in " + label)
    return value

def source_path(root, source):
    if source is None:
        return CORE
    rel = Path(source)
    if rel.is_absolute():
        raise Conflict("Source must be relative to the target project")
    current = root
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            raise Conflict("Symlink in source path")
    return current.resolve()

def check_linked_pending(directory):
    transactions = transaction_core()
    try:
        transactions.require_clear(transactions.linked_journal(directory), "aek.py recover-interrupted")
    except transactions.TransactionError as exc:
        raise Conflict(str(exc)) from exc

def runtime_files(directory):
    check_linked_pending(directory)
    if not directory.is_dir() or directory.is_symlink():
        raise Conflict("KIT source is unavailable; restore the pinned checkout or provide --source")
    files = {}
    for path in sorted(directory.iterdir()):
        if path.name == "__pycache__" and path.is_dir() and not path.is_symlink():
            continue
        if path.is_symlink():
            raise Conflict("KIT source contains a symlink")
        if not path.is_file() or not (path.suffix in {".md", ".py"} or path.name in {"VERSION", "LICENSE"}):
            raise Conflict("KIT source contains an unsupported resource: " + path.name)
        files[path.name] = path.read_bytes()
    check_linked_pending(directory)
    return files

def bundle(directory):
    files = runtime_files(directory)
    if "VERSION" not in files:
        raise Conflict("KIT source is incomplete")
    version = files["VERSION"].decode().strip()
    if not required_for(version).issubset(files):
        raise Conflict("KIT source is incomplete")
    return version, files

def validate_skill_bundle(directory):
    """Validate AEK's shipped metadata and both standalone license notices."""
    version, files = bundle(directory / "core")
    skill = (directory / "SKILL.md").read_text(encoding="utf-8")
    header = skill.split("---", 2)
    if len(header) != 3 or header[0].strip():
        raise Conflict("Skill frontmatter is missing")
    if re.findall(r"(?m)^name: ([^\n]+)$", header[1]) != ["agent-engineering-kit"]:
        raise Conflict("Skill name differs from package identity")
    if len(re.findall(r"(?m)^description: [^\n]+$", header[1])) != 1:
        raise Conflict("Skill description is missing")
    metadata = re.findall(r"(?m)^metadata:\s*\n((?:[ \t]+[^\n]*\n?)*)", header[1])
    declared = re.findall(r"(?m)^  version: [\"']?([^\s\"']+)[\"']?\s*$", metadata[0] if len(metadata) == 1 else "")
    if declared != [version]:
        raise Conflict("Skill metadata version differs from core VERSION")
    if (directory / "LICENSE").read_bytes() != files["LICENSE"]:
        raise Conflict("Standalone skill and core license notices differ")
    return version, files

def state_for(root):
    raw = read(root, ".aek/state.json")
    if raw is None:
        raise Conflict("AEK is not installed")
    state = load_json(raw, "state.json")
    if (type(state.get("schema_version")) is not int or state.get("schema_version") != 1 or not isinstance(state.get("strategy"), str) or state.get("strategy") not in {"vendored", "linked"}
            or not isinstance(state.get("kit_version"), str)):
        raise Conflict("Unsupported installation state; use a compatible KIT version")
    parse_version(state["kit_version"])
    hashes = state.get("baselines")
    if not isinstance(hashes, dict) or not required_for(state["kit_version"]).issubset(hashes):
        raise Conflict("Invalid installation baselines")
    for name, value in hashes.items():
        if (not name or Path(name).name != name or "/" in name or "\\" in name
                or not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value)):
            raise Conflict("Invalid managed file baseline")
    if state["strategy"] == "linked":
        if not isinstance(state.get("source"), str) or Path(state["source"]).is_absolute():
            raise Conflict("Invalid linked source")
    return state

def project_for(root):
    project = load_json(read(root, ".aek/project.json"), "project.json")
    authority = project.get("authority")
    if (type(project.get("schema_version")) is not int or project["schema_version"] != 1
            or not isinstance(authority, dict) or not isinstance(authority.get("publication"), bool)
            or not isinstance(authority.get("write_scope"), list)
            or not all(isinstance(x, str) for x in authority["write_scope"])
            or not isinstance(project.get("checks"), list)):
        raise Conflict("Unsupported or incomplete project adaptation schema")
    if read(root, ".aek/local.md") is None:
        raise Conflict("Local adaptation file is missing")
    return project

@lru_cache(maxsize=1)
def transaction_core():
    """Load the transaction code beside this trusted verifier, never from a target."""
    source = CORE / "transaction.py"
    module = ModuleType("aek_transaction")
    module.__file__ = str(source)
    try:
        exec(compile(source.read_bytes(), str(source), "exec"), module.__dict__)
    except (OSError, ImportError, SyntaxError) as exc:
        raise Conflict("Transaction runtime unavailable: " + str(exc)) from exc
    return module

def project_journal(root):
    return transaction_core().project_journal(root)

def check_project_pending(root):
    transactions = transaction_core()
    try:
        transactions.require_clear(project_journal(root), "aek.py recover-interrupted")
    except transactions.TransactionError as exc:
        raise Conflict(str(exc)) from exc

@contextmanager
def locked(journal, recovering=False):
    transactions = transaction_core()
    try:
        if not recovering:
            transactions.require_clear(journal.path, "aek.py recover-interrupted")
        with transactions.writer(journal.path, recovering=recovering):
            if not recovering:
                transactions.require_clear(journal.path, "aek.py recover-interrupted")
            yield
    except transactions.TransactionError as exc:
        raise Conflict(str(exc)) from exc

@contextmanager
def locked_pin(root):
    transactions = transaction_core()
    path = safe(root, ".aek/state.json")
    try:
        with transactions.hold_pin(path):
            yield
    except transactions.TransactionError as exc:
        raise Conflict(str(exc)) from exc

@contextmanager
def locked_project(journal, recovering=False):
    if os.name == "nt":
        transactions = transaction_core()
        try:
            # Validate and guard the destination before creating filesystem locks,
            # including the first installation where there is no pin file yet.
            with transactions.hold_windows_pin(journal.target), locked(journal, recovering=recovering):
                read(journal.target, ".aek/state.json")
                yield
        except transactions.TransactionError as exc:
            raise Conflict(str(exc)) from exc
        return
    with locked(journal, recovering=recovering):
        if read(journal.target, ".aek/state.json") is None:
            yield
        else:
            with locked_pin(journal.target):
                yield

def project_write(operation):
    @wraps(operation)
    def run(target, *args, **kwargs):
        root = project_root(target)
        check_project_pending(root)
        result = operation(root, None, *args, **kwargs)
        if result is not None:
            return result
        journal = transaction_core().Journal(project_journal(root), root, "project")
        with locked_project(journal):
            return operation(root, journal, *args, **kwargs)
    return run

def transact(root, changes, journal=None, validate=None, expected=None):
    transactions = transaction_core()
    if journal is None:
        journal = transactions.Journal(project_journal(root), root, "project")
        with locked_project(journal):
            return transact(root, changes, journal, validate, expected)
    return transactions.FileTransaction(journal, lambda name: safe(root, name)).apply(changes, validate, expected)

def recovery_path(root, name, baselines=None):
    parts = name.split("/")
    if baselines is None:
        if name in PROJECT_METADATA:
            return safe(root, name)
        if len(parts) != 3 or parts[:2] != [".aek", "runtime"]:
            raise Conflict("Unrecognized managed project path in transaction: " + name)
    elif name not in baselines:
        raise Conflict("Transaction path is outside the installed linked baseline: " + name)
    if not parts[-1] or parts[-1] in (".", "..") or "\\" in name or ":" in name:
        raise Conflict("Invalid recovery path: " + name)
    return safe(root, name)

def recover_interrupted(target, allow_linked_write=False):
    root = project_root(target)
    tx = transaction_core()
    journal = tx.Journal(project_journal(root), root, "project")
    if tx.present(journal.path) or tx.present(journal.path.with_name(journal.path.name + ".lock")):
        with locked_project(journal, recovering=True):
            if tx.present(journal.path):
                result = tx.FileTransaction(journal, lambda name: recovery_path(root, name)).recover()
                return {"status": "recovered", "outcome": result}
    approval = project_metadata(root)
    raw_state = approval[".aek/state.json"]
    state = state_for(root) if raw_state is not None else None
    result = "unchanged"
    if state is not None and state["strategy"] == "linked":
        destination = source_path(root, state["source"])
        linked = linked_transaction(destination, state)
        if tx.present(linked.path) or tx.present(linked.path.with_name(linked.path.name + ".lock")):
            if not allow_linked_write:
                raise Conflict("Recovering a linked transaction requires explicit --allow-linked-write")

            def recheck_linked():
                if project_metadata(root) != approval or source_path(root, state["source"]) != destination:
                    raise Conflict("Installed pin or linked authority changed; inspect it before recovering")

            with locked_pin(root), locked(linked, recovering=True):
                if tx.present(linked.path):
                    result = tx.FileTransaction(
                        linked, lambda name: recovery_path(destination, name, state["baselines"])
                    ).recover(recheck_linked)
    return {"status": "unchanged" if result == "unchanged" else "recovered", "outcome": result}

def linked_transaction(destination, state):
    tx = transaction_core()
    try:
        binding = digest(encoded({"kit_version": state["kit_version"], "baselines": state["baselines"]}))
        return tx.Journal(tx.linked_journal(destination), destination, "linked", binding)
    except tx.TransactionError as exc:
        raise Conflict(str(exc)) from exc

def marker_check(data, version):
    block = block_for(version)
    if data is None or data.count(BEGIN) != 1 or data.count(END) != 1 or data.count(block) != 1:
        raise Conflict("AGENTS.md AEK block was changed or is ambiguous; reconcile it manually")
    return block

@project_write
def install(root, journal, mode="adopt", strategy="vendored", source=None, reuse_adaptations=False):
    if strategy == "linked" and source is None:
        raise Conflict("Linked installation requires an explicit project-relative --source")
    directory = source_path(root, source)
    version, files = bundle(directory)
    raw_state = read(root, ".aek/state.json")
    if raw_state is not None:
        state = state_for(root)
        expected_source = Path(os.path.relpath(directory, root)).as_posix() if strategy == "linked" else None
        if (state["kit_version"] != version or state["strategy"] != strategy
                or state.get("source") != expected_source
                or state["baselines"] != {name: digest(data) for name, data in files.items()}):
            raise Conflict("Different installation already exists; use upgrade after reviewing the plan")
        result = audit(root)
        if result["static_validation"] != "pass":
            raise Conflict("Existing installation needs reconciliation; rerun did not modify it")
        return {"status": "unchanged", "kit_version": version, "needs_agent_review": True}
    agents = read(root, "AGENTS.md")
    if agents is not None and (BEGIN in agents or END in agents):
        raise Conflict("Unmanaged AEK marker already exists")
    aek = safe(root, ".aek")
    if reuse_adaptations:
        project_for(root)
        remaining = {path.name for path in aek.iterdir()} - {"project.json", "local.md"}
        if remaining == {"runtime"}:
            runtime = safe(root, ".aek/runtime")
            if runtime.is_dir() and not any(runtime.iterdir()):
                remaining.clear()
        if remaining:
            raise Conflict("Unmanaged .aek content blocks reuse: " + ", ".join(sorted(remaining)))
    elif aek.exists() and any(aek.iterdir()):
        raise Conflict("Unmanaged .aek directory already exists; review before adoption")
    state = {"schema_version": 1, "kit_version": version, "strategy": strategy,
             "source": Path(os.path.relpath(directory, root)).as_posix() if strategy == "linked" else None,
             "baselines": {name: digest(data) for name, data in files.items()},
             "agents_created": agents is None, "mode": mode}
    changes = {"AGENTS.md": (agents or b"") + block_for(version), ".aek/ENTRY.md": entry_for(version, strategy),
               ".aek/state.json": encoded(state)}
    if not reuse_adaptations:
        project = {"schema_version": 1, "project": {"summary": None, "architecture": None},
                   "authority": {"execution": "task-scoped", "write_scope": [], "publication": False},
                   "checks": [], "review": {"status": "pending", "evidence": []}}
        changes[".aek/project.json"] = encoded(project)
        changes[".aek/local.md"] = (
            b"# Local adaptations\n\nRecord project decisions, scope, checks, and justified deviations here.\n"
            b"Unresolved product decisions remain questions for the owner.\n"
        )
    if strategy == "vendored":
        changes.update({".aek/runtime/" + name: data for name, data in files.items()})
    if journal is None:
        return None
    written = transact(root, changes, journal)
    result = {"status": "installed", "kit_version": version, "changed": written,
              "needs_agent_review": True, "note": "Installation is not project or behavioral validation"}
    if reuse_adaptations:
        result["reused_adaptations"] = True
    return result

def audit(target):
    root = project_root(target)
    check_project_pending(root)
    state = state_for(root)
    errors, local_changes = [], []
    try:
        marker_check(read(root, "AGENTS.md"), state["kit_version"])
    except Conflict as exc:
        errors.append(str(exc))
    if read(root, ".aek/ENTRY.md") != entry_for(state["kit_version"], state["strategy"]):
        errors.append("Installed entrypoint is missing or changed")
    try:
        project_for(root)
    except Conflict as exc:
        errors.append(str(exc))
    if state["strategy"] == "linked":
        try:
            files = runtime_files(source_path(root, state["source"]))
        except Conflict as exc:
            files = None
            errors.append(str(exc))
    else:
        files = {}
        for name in state["baselines"]:
            value = read(root, ".aek/runtime/" + name)
            if value is not None:
                files[name] = value
    if files is not None:
        for name, expected in state["baselines"].items():
            if name not in files:
                errors.append("Runtime dependency missing: " + name)
            elif digest(files[name]) != expected:
                local_changes.append(name)
        if state["strategy"] == "linked" and set(files) != set(state["baselines"]):
            errors.append("Linked KIT file set differs from pin")
    if state["strategy"] == "vendored":
        runtime = safe(root, ".aek/runtime")
        if runtime.is_dir():
            extras = [p.name for p in runtime.iterdir() if p.name != "__pycache__" and p.name not in state["baselines"]]
            if extras:
                errors.append("Untracked runtime content: " + ", ".join(sorted(extras)))
    if local_changes:
        errors.append("Runtime differs from upstream baseline; review local adaptations")
    if files is not None and "VERSION" in files:
        try:
            actual_version = files["VERSION"].decode().strip()
            parse_version(actual_version)
            if actual_version != state["kit_version"]:
                errors.append("Runtime VERSION differs from installed pin")
        except (Conflict, UnicodeError) as exc:
            errors.append("Invalid runtime VERSION: " + str(exc))
    check_project_pending(root)
    return {"static_validation": "fail" if errors else "pass", "errors": errors,
            "local_runtime_changes": local_changes, "kit_version": state["kit_version"],
            "needs_agent_review": True, "behavioral_validation": "not_performed",
            "product_runtime_validation": "not_performed",
            "review_required": ["instruction conflicts and applicability", "direct and indirect consumers",
                                "authority and routing", "actual checks and evidence", "risk-based independent review"]}

def hashes(files):
    return {name: digest(data) for name, data in files.items()}

def project_metadata(root):
    return {name: read(root, name) for name in PROJECT_METADATA}

def describe_difference(before, after):
    return [{"path": name,
             "action": "added" if before.get(name) is None else "removed" if after.get(name) is None else "modified",
             "before_sha256": before.get(name), "after_sha256": after.get(name)}
            for name in sorted(set(before) | set(after)) if before.get(name) != after.get(name)]

def upgrade_plan(root, source, allow_major):
    check_project_pending(root)
    metadata = project_metadata(root)
    state = state_for(root)
    agents = metadata["AGENTS.md"]
    old_block = marker_check(agents, state["kit_version"])
    if metadata[".aek/ENTRY.md"] != entry_for(state["kit_version"], state["strategy"]):
        raise Conflict("Installed entrypoint changed; reconcile it before upgrading")
    project_for(root)
    old_directory = source_path(root, state["source"]) if state["strategy"] == "linked" else safe(root, ".aek/runtime")
    if state["strategy"] == "linked":
        check_linked_pending(old_directory)
    missing = [name for name in sorted(required_for(state["kit_version"])) if read(old_directory, name) is None]
    if missing:
        raise Conflict("Required installed runtime missing: " + ", ".join(missing)
                       + "; restore the exact pin with aek.py restore before upgrading")
    installed_version = read(old_directory, "VERSION")
    if (installed_version is None or digest(installed_version) != state["baselines"]["VERSION"]
            or installed_version.decode().strip() != state["kit_version"]):
        raise Conflict("Installed version identity is unavailable or inconsistent; restore the exact pin first")
    directory = source_path(root, source if source is not None else state["source"]) if state["strategy"] == "linked" else source_path(root, source)
    version, files = bundle(directory)
    old_order, new_order = parse_version(state["kit_version"]), parse_version(version)
    incoming_hashes = hashes(files)
    if new_order < old_order:
        raise Conflict("Downgrade is not an upgrade; review a separate rollback plan")
    if new_order == old_order and incoming_hashes != state["baselines"]:
        raise Conflict("Same version precedence has different content; publish a newer version")
    if new_order[0] != old_order[0] and not allow_major:
        raise Conflict("Major upgrade requires a reviewed migration and explicit --allow-major")
    originals = metadata.copy()
    retained = []
    linked_sources = {}
    if state["strategy"] == "linked":
        if source is None and audit(root)["static_validation"] != "pass":
            raise Conflict("Linked source changed or unavailable; provide a separate pinned --source")
        try:
            old_version, old_files = bundle(old_directory)
        except Conflict as exc:
            raise Conflict("Cannot use the previous linked source in a three-way upgrade: " + str(exc)) from exc
        current_hashes = hashes(old_files)
        if old_directory == directory and current_hashes != state["baselines"]:
            raise Conflict("Changed linked source must be restored; use a separate pinned new source")
        diverged = [name for name in set(state["baselines"]) | set(current_hashes)
                    if current_hashes.get(name) != state["baselines"].get(name)
                    and current_hashes.get(name) != incoming_hashes.get(name)]
        if diverged:
            raise Conflict("Linked local adaptations would be lost (nothing changed): " + ", ".join(sorted(diverged)))
        changes = {}
        linked_sources = {old_directory: current_hashes, directory: incoming_hashes}
    else:
        changes, conflicts, current_hashes = {}, [], {}
        for name in sorted(set(state["baselines"]) | set(files)):
            old = state["baselines"].get(name)
            path = ".aek/runtime/" + name
            current = read(root, path)
            originals[path] = current
            current_hash = digest(current) if current is not None else None
            if current is not None:
                current_hashes[name] = current_hash
            new = files.get(name)
            new_hash = digest(new) if new is not None else None
            if current_hash == old:
                changes[path] = new
            elif new_hash == old:
                retained.append({"name": name, "state": "missing" if current is None else "modified"})
            elif current_hash != new_hash:
                conflicts.append(name)
        if conflicts:
            raise Conflict("Three-way upgrade conflict (nothing changed): " + ", ".join(conflicts))
        if old_directory.is_dir():
            extras = sorted(path.name for path in old_directory.iterdir()
                            if path.name != "__pycache__" and path.name not in state["baselines"] and path.name not in files)
            retained.extend({"name": name, "state": "untracked"} for name in extras)
    next_state = dict(state, kit_version=version, baselines=incoming_hashes)
    if state["strategy"] == "linked":
        next_state["source"] = Path(os.path.relpath(directory, root)).as_posix()
    new_block = block_for(version)
    if new_block != old_block:
        changes["AGENTS.md"] = agents.replace(old_block, new_block, 1)
    changes[".aek/ENTRY.md"] = entry_for(version, state["strategy"])
    changes[".aek/state.json"] = encoded(next_state)
    changes = {name: data for name, data in changes.items() if originals[name] != data}
    report = {
        "status": "preview", "current_kit_version": state["kit_version"], "kit_version": version,
        "strategy": state["strategy"], "changes": describe_difference(
            hashes({name: originals[name] for name in changes if originals[name] is not None}),
            hashes({name: data for name, data in changes.items() if data is not None})),
        "runtime_pin_difference": describe_difference(state["baselines"], incoming_hashes),
        "retained_runtime_changes": retained, "expected_static_validation": "fail" if retained else "pass",
        "needs_agent_review": True,
    }
    report["preview_id"] = digest(encoded({
        "project": str(root), "incoming_directory": str(directory), "incoming": incoming_hashes,
        "installed_runtime": current_hashes, "managed": hashes({k: v for k, v in originals.items() if v is not None}),
        "result": report,
    }))
    check_project_pending(root)
    return report, changes, originals, linked_sources

def upgrade(target, source=None, allow_major=False, preview=False, expect_preview=None):
    root = project_root(target)
    if expect_preview is not None and (preview or re.fullmatch(r"[a-f0-9]{64}", expect_preview) is None):
        raise Conflict("--expect-preview requires a SHA-256 preview ID and an applying upgrade")
    report, changes, _, _ = upgrade_plan(root, source, allow_major)
    if expect_preview is not None and report["preview_id"] != expect_preview:
        raise Conflict("Upgrade inputs changed since the approved preview; review a new --preview")
    if preview:
        return report
    result = {"status": "unchanged", "kit_version": report["kit_version"], "changed": [],
              "needs_agent_review": True}
    if not changes:
        return result
    journal = transaction_core().Journal(project_journal(root), root, "project")
    with locked_project(journal):
        verified, changes, originals, linked_sources = upgrade_plan(root, source, allow_major)
        if verified["preview_id"] != report["preview_id"]:
            raise Conflict("Upgrade inputs changed while opening the transaction; review a new --preview")

        def recheck_inputs():
            for name in PROJECT_METADATA:
                if read(root, name) not in (originals[name], changes.get(name, originals[name])):
                    raise Conflict("Project rules or identity changed during upgrade; review a new --preview: " + name)
            for directory, expected in linked_sources.items():
                if hashes(bundle(directory)[1]) != expected:
                    raise Conflict("Linked source changed during upgrade; inspect it before retrying")

        written = transact(root, changes, journal, recheck_inputs, originals)
        result.update(status="upgraded", changed=written)
        try:
            integrity = audit(root)
            result.update(resulting_static_validation=integrity["static_validation"], integrity_findings=integrity["errors"])
        except (Conflict, OSError, UnicodeError) as exc:
            result.update(resulting_static_validation="unverified", integrity_findings=[str(exc)])
    return result

def overview_project(target, source):
    result = {"target": str(target), "status": "unavailable", "assessed": False, "complete": False}
    try:
        root = project_root(target)
    except (Conflict, OSError) as exc:
        result["error"] = str(exc)
        return result
    try:
        check_project_pending(root)
    except (Conflict, OSError) as exc:
        result.update(status="recovery_required", error=str(exc))
        return result
    try:
        raw = read(root, ".aek/state.json")
        if raw is None:
            agents = read(root, "AGENTS.md") or b""
            if read(root, ".aek/ENTRY.md") is not None or BEGIN in agents or END in agents:
                raise Conflict("Managed entry exists without installation state; reconcile it")
            state = None
            result.update(status="not_installed", installed_integrity="not_applicable", assessed=True)
        else:
            state = state_for(root)
            result.update(status="installed", kit_version=state["kit_version"], strategy=state["strategy"], assessed=True)
    except (Conflict, OSError, UnicodeError) as exc:
        result.update(status="invalid_state", error=str(exc))
        return result

    finished = True
    if state is not None:
        try:
            integrity = audit(root)
            result.update(installed_integrity=integrity["static_validation"], integrity_findings=integrity["errors"])
            if integrity["static_validation"] == "fail":
                result["status"] = "degraded"
            if state["strategy"] == "linked":
                try:
                    directory = source_path(root, state["source"])
                    check_linked_pending(directory)
                    result["linked_source"] = "available" if directory.is_dir() else "unavailable"
                except (Conflict, OSError) as exc:
                    result.update(linked_source="unavailable", source_error=str(exc))
                finished = result["linked_source"] == "available"
        except (Conflict, OSError, UnicodeError) as exc:
            result.update(status="degraded", installed_integrity="unverified", integrity_findings=[str(exc)])
            finished = False

    result["comparison"] = {"status": "not_requested"}
    if source is not None:
        try:
            version, files = bundle(source_path(root, source))
            result["comparison"] = {"status": "available", "kit_version": version}
            if state is not None:
                result["comparison"]["runtime_pin_difference"] = describe_difference(state["baselines"], hashes(files))
        except (Conflict, OSError, UnicodeError) as exc:
            result["comparison"] = {"status": "unavailable", "error": str(exc)}
            finished = False
    result["complete"] = finished
    return result

def overview(targets, source=None):
    if source is not None and Path(source).is_absolute():
        raise Conflict("Source must be relative to each target project")
    projects = [overview_project(target, source) for target in targets]
    if projects and all(project["complete"] for project in projects):
        status = "complete"
    elif any(project["assessed"] for project in projects):
        status = "partial"
    else:
        status = "unavailable"
    return {"status": status, "projects": projects}

def restore(target, source, replace=None, allow_linked_write=False):
    """Restore an exact pin, never infer that a local edit is corruption."""
    if source is None:
        raise Conflict("Recovery requires an explicit trusted source")
    root = project_root(target)
    check_project_pending(root)
    approval = project_metadata(root)
    state = state_for(root)
    marker_check(approval["AGENTS.md"], state["kit_version"])
    if approval[".aek/ENTRY.md"] != entry_for(state["kit_version"], state["strategy"]):
        raise Conflict("Installed entrypoint changed; reconcile it before restoring runtime")
    project_for(root)
    version, files = bundle(source_path(root, source))
    if (version != state["kit_version"]
            or {name: digest(data) for name, data in files.items()} != state["baselines"]):
        raise Conflict("Recovery source does not match the pinned version and complete hash manifest")
    selected = set(replace or [])
    if not selected.issubset(state["baselines"]):
        raise Conflict("Replacement names must be pinned runtime filenames")
    linked = state["strategy"] == "linked"
    if linked and not allow_linked_write:
        raise Conflict("Restoring a linked dependency requires explicit --allow-linked-write within authorized scope")
    destination = source_path(root, state["source"]) if linked else safe(root, ".aek/runtime")
    tx = transaction_core()
    journal = linked_transaction(destination, state) if linked else tx.Journal(project_journal(root), root, "project")
    try:
        tx.require_clear(journal.path, "aek.py recover-interrupted")
    except tx.TransactionError as exc:
        raise Conflict(str(exc)) from exc
    changes = restore_changes(destination, files, state["baselines"], selected, journal if linked else None)

    def recheck_approval():
        if project_metadata(root) != approval:
            raise Conflict("Installed pin or local authority changed during recovery; inspect the project before retrying")
        if linked and source_path(root, state["source"]) != destination:
            raise Conflict("Linked destination changed during recovery; inspect the project before retrying")

    written = []
    if changes:
        if linked:
            with locked_pin(root), locked(journal):
                recheck_approval()
                changes = restore_changes(destination, files, state["baselines"], selected, journal)
                written = transact(destination, changes, journal, recheck_approval)
        else:
            with locked_project(journal):
                recheck_approval()
                changes = restore_changes(destination, files, state["baselines"], selected)
                written = [path.removeprefix(".aek/runtime/") for path in
                           transact(root, {".aek/runtime/" + name: data for name, data in changes.items()}, journal)]
    report = audit(root)
    return {"status": "restored" if written else "unchanged", "kit_version": version,
            "changed": written, "destination": "linked_source" if linked else ".aek/runtime",
            "static_validation": report["static_validation"], "errors": report["errors"],
            "needs_agent_review": True, "note": "Pin and project adaptations were not changed"}

def restore_changes(destination, files, baselines, selected, journal=None):
    if destination.exists():
        ignored = {"__pycache__"}
        if journal is not None and journal.path.parent == destination:
            ignored.add(journal.path.name + ".lock")
        extras = [p.name for p in destination.iterdir() if p.name not in ignored and p.name not in files]
        if extras:
            raise Conflict("Untracked runtime content must be reviewed before recovery: " + ", ".join(sorted(extras)))
    changes = {}
    for name, data in files.items():
        current = read(destination, name)
        if current is None:
            changes[name] = data
        elif digest(current) != baselines[name]:
            if name not in selected:
                raise Conflict("Existing divergence may be a local adaptation; explicit --replace required: " + name)
            changes[name] = data
    return changes

@project_write
def uninstall(root, journal):
    state = state_for(root)
    agents = read(root, "AGENTS.md")
    block = marker_check(agents, state["kit_version"])
    changes = {}
    if state["strategy"] == "vendored":
        for name, expected in state["baselines"].items():
            current = read(root, ".aek/runtime/" + name)
            if current is not None and digest(current) != expected:
                raise Conflict("Runtime has local edits; preserve/reconcile before uninstalling")
            changes[".aek/runtime/" + name] = None
    if read(root, ".aek/ENTRY.md") != entry_for(state["kit_version"], state["strategy"]):
        raise Conflict("Installed entrypoint changed; reconcile it before uninstalling")
    remaining = agents.replace(block, b"", 1)
    changes["AGENTS.md"] = None if state.get("agents_created") and remaining == b"" else remaining
    changes[".aek/ENTRY.md"] = None
    changes[".aek/state.json"] = None
    if journal is None:
        return None
    written = transact(root, changes, journal)
    return {"status": "uninstalled", "changed": written,
            "preserved": [".aek/project.json", ".aek/local.md", "unmanaged files"]}

def check_evidence(path, required):
    value = load_json(Path(path).read_bytes(), "evidence")
    expected = json.loads(Path(required).read_text())
    if isinstance(expected, dict):
        expected = expected.get("required_ids")
    def ids(items):
        return (isinstance(items, list) and all(isinstance(x, str) and x for x in items)
                and len(set(items)) == len(items))
    if not ids(expected) or not expected:
        raise Conflict("Required manifest must contain distinct nonempty case IDs")
    for key in ("command", "environment", "revision"):
        if not isinstance(value.get(key), str) or not value[key].strip():
            raise Conflict("Evidence requires a nonempty " + key)
    tests = value.get("tests")
    if not isinstance(tests, dict):
        raise Conflict("Evidence requires test counts and IDs")
    names = ("total", "passed", "failed", "skipped")
    if any(type(tests.get(name)) is not int or tests[name] < 0 for name in names):
        raise Conflict("Test counts must be nonnegative integers")
    completed = tests.get("completed_ids")
    if not ids(completed) or set(completed) != set(expected):
        raise Conflict("Completed cases differ from mandatory IDs, or contain duplicates")
    for key in ("skipped_ids", "expected_failure_ids", "unexpected_success_ids"):
        if tests.get(key) != []:
            raise Conflict("Mandatory evidence cannot contain skips or expected/unexpected failures")
    if (tests["total"] != tests["passed"] + tests["failed"] + tests["skipped"]
            or tests["passed"] != len(completed) or tests["passed"] < 1
            or tests["failed"] != 0 or tests["skipped"] != 0 or value.get("result") != "passed"):
        raise Conflict("Evidence is not passing: require executed mandatory cases and zero failures/skips")
    return {"evidence_structure": "accepted", "executed": tests["passed"],
            "authenticity": "requires_independent_verification", "behavioral_validation": "not_performed"}

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "work":
        # Resolve our own reviewed sibling, never a CWD/PYTHONPATH lookalike.
        try:
            source = CORE / "workflow.py"
            module = ModuleType("aek_workflow")
            module.__file__ = str(source)
            # Compile the verified sibling source bytes directly; do not allow a
            # stale or unchecked __pycache__ entry to select different code.
            exec(compile(source.read_bytes(), str(source), "exec"), module.__dict__)
            return module.main(argv[1:])
        except (OSError, ImportError, SyntaxError) as exc:
            print(json.dumps({"status": "error", "error": "Workflow runtime unavailable: " + str(exc)}))
            return 2
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("work", help="Offline task, repair, delegation and stability records; work --help")
    ins = sub.add_parser("install", help="Install instructions after agent discovery")
    ins.add_argument("target")
    ins.add_argument("--mode", choices=["initialize", "adopt"], default="adopt")
    ins.add_argument("--strategy", choices=["vendored", "linked"], default="vendored")
    ins.add_argument("--source", help="Core directory relative to target; ../ may point outside it (read access required)")
    ins.add_argument("--reuse-adaptations", action="store_true", help="Explicitly reuse compatible project.json and local.md")
    for command in ("audit", "upgrade", "uninstall"):
        item = sub.add_parser(command)
        item.add_argument("target")
        if command == "upgrade":
            item.add_argument("--source", help="New core directory, relative to target")
            item.add_argument("--allow-major", action="store_true", help="Only after reviewing an authorized migration")
            preview = item.add_mutually_exclusive_group()
            preview.add_argument("--preview", action="store_true", help="Show the bounded upgrade without writing")
            preview.add_argument("--expect-preview", help="Apply only if this reviewed preview ID still matches")
    summary = sub.add_parser("overview", help="Compare explicitly named project pins without writing")
    summary.add_argument("targets", nargs="+")
    summary.add_argument("--source", help="Trusted comparison core, relative to each target")
    item = sub.add_parser("restore", help="Restore unavailable runtime from an exact trusted pin")
    item.add_argument("target")
    item.add_argument("--source", required=True, help="Trusted exact-pinned core, relative to target")
    item.add_argument("--replace", action="append", default=[], help="Explicitly replace a confirmed damaged runtime filename")
    item.add_argument("--allow-linked-write", action="store_true", help="Only when writing the original linked source is authorized")
    recover = sub.add_parser("recover-interrupted", help="Explicitly recover an interrupted AEK transaction")
    recover.add_argument("target")
    recover.add_argument("--allow-linked-write", action="store_true", help="Only when writing the original linked source is authorized")
    item = sub.add_parser("check-evidence")
    item.add_argument("path")
    item.add_argument("--required", required=True, help="Independent mandatory case manifest")
    args = vars(parser.parse_args(argv))
    command = args.pop("command")
    try:
        result = globals()[command.replace("-", "_")](**args)
        print(json.dumps(result, indent=2, sort_keys=True))
        if command == "overview":
            return {"complete": 0, "partial": 1, "unavailable": 2}[result["status"]]
        return 2 if result.get("static_validation") == "fail" else 0
    except (Conflict, OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}))
        return 2
    except KeyboardInterrupt:
        print(json.dumps({"status": "interrupted", "error": "Operation interrupted; inspect the target before retrying"}))
        return 130

if __name__ == "__main__":
    sys.exit(main())
