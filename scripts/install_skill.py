#!/usr/bin/env python3
"""Install or explicitly repair the complete AEK skill. No network operations."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from types import ModuleType

SOURCE = Path(__file__).resolve().parents[1] / "skills" / "agent-engineering-kit"
RECEIPT = ".aek-skill-receipt.json"


def hashes(root):
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("Symlinks are not accepted in skill bundles")
        if p.is_file() and p.name != RECEIPT and "__pycache__" not in p.parts and p.suffix != ".pyc":
            result[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def load_verifier():
    # This is the verifier from the reviewed source being run, never the damaged target.
    path = SOURCE / "core" / "aek.py"
    module = ModuleType("aek_source_validator")
    module.__file__ = str(path)
    try:
        exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
        return module, module.transaction_core()
    except (OSError, ImportError, SyntaxError, AttributeError) as exc:
        raise ValueError("Incomplete or inconsistent source bundle: " + str(exc)) from exc


def source_identity(validator):
    try:
        version, unused = validator.validate_skill_bundle(SOURCE)
    except validator.Conflict as exc:
        raise ValueError("Incomplete or inconsistent source bundle: " + str(exc)) from exc
    return version


def existing_skill(target, args):
    if not target.exists():
        return {}, None, None
    current = hashes(target)
    receipt = target / RECEIPT
    if not receipt.is_file():
        raise ValueError("Existing skill has no AEK receipt; preserve it and choose another directory")
    receipt_bytes = receipt.read_bytes()
    state = json.loads(receipt_bytes)
    if (not isinstance(state, dict) or type(state.get("schema")) is not int or state["schema"] != 1
            or not isinstance(state.get("files"), dict) or not isinstance(state.get("version"), str)):
        raise ValueError("Unsupported skill receipt; inspect it before update or removal")
    if not args.repair and state["files"] != current:
        raise ValueError("Installed skill changed; inspect local edits or repair the exact pin before updating")
    return current, state, receipt_bytes


def inspect_installation(target, args, validator, transactions):
    identity = transactions.directory_identity(target)
    tree = transactions.tree_snapshot(target)
    current, state, receipt_bytes = existing_skill(target, args)
    if transactions.directory_identity(target) != identity:
        raise ValueError("Skill destination changed during preflight")
    if args.uninstall:
        return {"tree": tree, "identity": identity,
                "result": {"removed": str(target), "project_installations": "unchanged"} if tree is None else None}
    incoming = hashes(SOURCE)
    version = source_identity(validator)
    verify_update(target, args, validator, incoming, version, current, state)
    return {"tree": tree, "identity": identity, "incoming": incoming, "version": version, "receipt": receipt_bytes,
            "result": {"status": "unchanged", "version": version, "path": str(target)}
                      if state is not None and current == incoming else None}


def maintain(target, args, validator, transactions):
    path = transactions.skill_journal(target)
    if args.recover_interrupted and not transactions.present(path) and not transactions.present(
            path.with_name(path.name + ".lock")):
        return {"status": "unchanged", "outcome": "unchanged"}

    journal = transactions.Journal(path, target, "global-skill")
    operation = transactions.SkillTransaction(journal)
    try:
        if not args.recover_interrupted:
            transactions.require_clear(path, "install_skill.py --recover-interrupted")
            planned = inspect_installation(target, args, validator, transactions)
            if planned["result"] is not None:
                return planned["result"]
        with transactions.writer(path, recovering=args.recover_interrupted):
            if args.recover_interrupted:
                if transactions.present(path):
                    outcome = operation.recover(allow_backup_permission_repair=True)
                    return {"status": "recovered", "outcome": outcome, "path": str(target)}
                return {"status": "unchanged", "outcome": "unchanged"}
            transactions.require_clear(path, "install_skill.py --recover-interrupted")
            if inspect_installation(target, args, validator, transactions) != planned:
                raise ValueError("Skill or release changed while opening the transaction; inspect it before retrying")
            before, before_id = planned["tree"], planned["identity"]
            if args.uninstall:
                operation.apply(None, before, before_id)
                return {"removed": str(target), "project_installations": "unchanged"}
            incoming, version = planned["incoming"], planned["version"]
            transactions.require_cleanup_access(SOURCE, copied_source=True)

            def stage(staged):
                shutil.copytree(SOURCE, staged, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                if hashes(staged) != incoming:
                    raise ValueError("Source changed while staging; installation was not modified")
                data = planned["receipt"] if args.repair else (
                    json.dumps({"schema": 1, "version": version, "files": incoming}, indent=2) + "\n"
                ).encode()
                (staged / RECEIPT).write_bytes(data)
                if os.name == "posix" and before is not None:
                    for name, old in before.items():
                        path = staged / name
                        if name == "." or path.is_dir() or path.is_file():
                            path.chmod(old[1] if isinstance(old, list) else old)

            operation.apply(stage, before, before_id)
            return {"status": "repaired" if args.repair else "installed", "version": version, "path": str(target)}
    except (transactions.TransactionError, validator.Conflict) as exc:
        raise ValueError(str(exc)) from exc


def verify_update(target, args, validator, incoming, version, current, state):
    if args.repair:
        selected = set(args.replace)
        if state is None or state["version"] != version or state["files"] != incoming:
            raise ValueError("Repair requires the exact installed version and complete receipt hashes")
        if not selected.issubset(incoming) or set(current) - set(incoming):
            raise ValueError("Unknown replacement or untracked installed content; review before repair")
        divergent = [name for name, digest in current.items() if digest != incoming[name] and name not in selected]
        if divergent:
            raise ValueError("Existing divergence may be a local adaptation; explicit --replace required: " + ", ".join(sorted(divergent)))
    elif state is not None:
        installed_version, unused = validator.validate_skill_bundle(target)
        if installed_version != state["version"]:
            raise ValueError("Installed version differs from its receipt")
        old_order, new_order = validator.parse_version(installed_version), validator.parse_version(version)
        if new_order < old_order:
            raise ValueError("Downgrade requires a separate rollback plan")
        if new_order == old_order and incoming != state["files"]:
            raise ValueError("Same version precedence has different content; use a newer release")
        if old_order[0] != new_order[0] and not args.allow_major:
            raise ValueError("Major update requires a reviewed migration and explicit --allow-major")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-dir", type=Path, default=Path.home() / ".agents" / "skills")
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--uninstall", action="store_true")
    operation.add_argument("--repair", action="store_true", help="Restore the exact installed receipt from this trusted release")
    operation.add_argument("--recover-interrupted", action="store_true", help="Explicitly recover an interrupted installation transaction")
    parser.add_argument("--replace", action="append", default=[], help="With --repair, explicitly replace a confirmed damaged relative file")
    parser.add_argument("--allow-major", action="store_true", help="Only after reviewing an authorized major migration")
    args = parser.parse_args()
    base = args.skills_dir.expanduser().absolute()
    target = base / "agent-engineering-kit"
    try:
        for p in [target, *target.parents]:
            if p.is_symlink():
                raise ValueError("Refusing symlinked installation path: " + str(p))
        if args.replace and not args.repair:
            raise ValueError("--replace is only accepted with --repair")
        if args.repair and not base.exists():
            raise ValueError("Repair requires an existing installed skill receipt")
        if args.uninstall and not base.exists():
            print(json.dumps({"removed": str(target), "project_installations": "unchanged"}))
            return 0
        validator, transactions = load_verifier()
        if not base.exists() and not args.recover_interrupted:
            source_identity(validator)
            base.mkdir(parents=True, exist_ok=True)
        print(json.dumps(maintain(target, args, validator, transactions)))
        return 0
    except KeyboardInterrupt:
        print(json.dumps({"status": "interrupted", "error": "Operation interrupted; inspect the target before retrying"}), file=sys.stderr)
        return 130
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    except Exception as exc:
        # A malformed trusted source's validator still fails closed with a recovery diagnostic.
        print(json.dumps({"error": "Source validation failed: " + str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
