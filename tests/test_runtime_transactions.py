"""Subprocess interruption checks on disposable AEK destinations."""
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills/agent-engineering-kit/core"
AEK = CORE / "aek.py"
INSTALLER = ROOT / "scripts/install_skill.py"
RECEIPT = ".aek-skill-receipt.json"

# Pause or interrupt only after the actual rename/replacement has succeeded.
CHILD = """
import json, os, runpy, shutil, signal, sys, time
from pathlib import Path

script, point, fault, signal_file, *args = sys.argv[1:]
original_replace = os.replace
original_rename = Path.rename
original_unlink = Path.unlink
original_mkdir = Path.mkdir
original_rmtree = shutil.rmtree
armed = True

def reached():
    global armed
    if not armed:
        return
    armed = False
    if signal_file != "-":
        Path(signal_file).write_text("reached")
    print("reached:" + point, flush=True)
    if fault == "soft":
        signal.raise_signal(signal.SIGINT)
    elif fault == "hard":
        if os.name == "posix":
            os.kill(os.getpid(), signal.SIGKILL)
        os._exit(99)
    else:
        deadline = time.monotonic() + 15
        while not Path(signal_file + ".continue").exists() and time.monotonic() < deadline:
            time.sleep(0.01)

def replace(source, destination):
    original_replace(source, destination)
    path = Path(destination)
    if str(path) == point or (point in ("prepare", "commit") and path.name == "record.json"
                             and json.loads(path.read_bytes())["phase"] == point + ("d" if point == "prepare" else "ted")):
        reached()

def rename(self, to):
    restored = original_rename(self, to)
    if point == "skill-backup" and Path(to).name == "previous":
        reached()
    return restored

def unlink(self, *args, **kwargs):
    original_unlink(self, *args, **kwargs)
    if "unlink:" + str(self) == point:
        reached()

def mkdir(self, *args, **kwargs):
    original_mkdir(self, *args, **kwargs)
    if "mkdir:" + str(self) == point:
        reached()

def rmtree(path, *args, **kwargs):
    if point == "skill-cleanup" and Path(path).name == "previous":
        (Path(path) / "SKILL.md").unlink()
        reached()
    original_rmtree(path, *args, **kwargs)

os.replace = replace
Path.rename = rename
Path.unlink = unlink
Path.mkdir = mkdir
shutil.rmtree = rmtree
sys.argv[:] = [script, *args]
runpy.run_path(script, run_name="__main__")
"""


def snapshot(root):
    return {path.relative_to(root).as_posix(): (
        stat.S_IMODE(path.stat().st_mode) if os.name == "posix" else None,
        path.read_bytes() if path.is_file() else None,
    ) for path in [root, *root.rglob("*")] if path.exists()}


class RuntimeTransactionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def shell(self, script, *args, expected=0, stderr=False):
        result = subprocess.run([sys.executable, "-IB", str(script), *map(str, args)],
                                capture_output=True, text=True, timeout=15)
        text = result.stderr if stderr else result.stdout
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(text)

    def interrupted(self, script, point, fault, *args):
        result = subprocess.run([sys.executable, "-IB", "-c", CHILD, str(script), str(point),
                                 fault, "-", *map(str, args)], capture_output=True, text=True, timeout=15)
        self.assertIn("reached:" + str(point), result.stdout)
        self.assertEqual(result.returncode, 130 if fault == "soft" else -9 if os.name == "posix" else 99,
                         result.stdout + result.stderr)

    def project(self, name):
        root = self.root / name
        root.mkdir()
        owner = root / "AGENTS.md"
        owner.write_bytes(b"Owner policy\r\n")
        owner.chmod(0o640)
        return root

    def test_project_interrupt_after_replace_restores_bytes_modes_and_directory(self):
        root = self.project("project")
        old = snapshot(root)
        self.interrupted(AEK, root / "AGENTS.md", "soft", "install", root)
        self.assertEqual(snapshot(root), old)
        result = self.shell(AEK, "recover-interrupted", root)
        self.assertEqual(result["status"], "unchanged")

    def test_project_process_death_requires_explicit_recovery_and_retry(self):
        root = self.project("project")
        old = snapshot(root)
        self.interrupted(AEK, root / "AGENTS.md", "hard", "install", root)
        pending = snapshot(root)
        self.assertNotEqual(pending, old)
        for args in (("audit", root), ("install", root), ("uninstall", root), ("upgrade", root, "--preview")):
            result = self.shell(AEK, *args, expected=2)
            self.assertIn("Unfinished AEK transaction", result["error"])
            self.assertEqual(snapshot(root), pending)
        result = self.shell(AEK, "overview", root, expected=2)["projects"][0]
        self.assertEqual(result["status"], "recovery_required")
        self.assertEqual(snapshot(root), pending)
        self.interrupted(AEK, root / "AGENTS.md", "hard", "recover-interrupted", root)
        self.assertEqual(self.shell(AEK, "recover-interrupted", root)["outcome"], "rolled_back")
        self.assertEqual(snapshot(root), old)
        self.assertEqual(self.shell(AEK, "recover-interrupted", root)["status"], "unchanged")
        self.shell(AEK, "install", root)
        self.assertEqual(self.shell(AEK, "audit", root)["static_validation"], "pass")

    def test_project_owner_edit_after_death_preserves_journal_and_bytes(self):
        root = self.project("project")
        owner = root / "AGENTS.md"
        self.interrupted(AEK, owner, "hard", "install", root)
        owner.write_bytes(b"Independent owner edit\n")
        pending = snapshot(root)
        result = self.shell(AEK, "recover-interrupted", root, expected=2)
        self.assertIn("changed outside the transaction", result["error"])
        self.assertEqual(snapshot(root), pending)

    def test_project_death_after_commit_finalizes_installed_pin(self):
        root = self.project("project")
        self.interrupted(AEK, "commit", "hard", "install", root)
        self.shell(AEK, "audit", root, expected=2)
        self.assertEqual(self.shell(AEK, "recover-interrupted", root)["outcome"], "committed")
        self.assertEqual(self.shell(AEK, "audit", root)["static_validation"], "pass")

    def test_project_death_before_first_write_rolls_back_empty_schedule(self):
        root = self.project("project")
        old = snapshot(root)
        self.interrupted(AEK, "prepare", "hard", "install", root)
        self.assertEqual((root / "AGENTS.md").read_bytes(), old["AGENTS.md"][1])
        self.assertEqual(self.shell(AEK, "recover-interrupted", root)["outcome"], "rolled_back")
        self.assertEqual(snapshot(root), old)

    def test_soft_interrupt_during_journal_creation_leaves_no_marker(self):
        project = self.project("project")
        base = self.root / "skills"
        base.mkdir()
        for root, script, marker, args in (
            (project, AEK, ".aek-transaction", ("install", project)),
            (base, INSTALLER, ".aek-skill-transaction", ("--skills-dir", base)),
        ):
            with self.subTest(script=script.name):
                old = snapshot(root)
                self.interrupted(script, "mkdir:" + str(root / marker), "soft", *args)
                self.assertEqual(snapshot(root), old)
                self.shell(script, *args)

    def test_project_late_owner_edit_blocks_partial_rollback_and_keeps_journal(self):
        root = self.project("project")
        old = snapshot(root)
        owner = root / "AGENTS.md"
        entry = root / ".aek/ENTRY.md"
        self.interrupted(AEK, entry, "hard", "install", root)
        staged_owner = owner.read_bytes()
        child = r"""
import runpy, sys
from pathlib import Path
script, project = sys.argv[1:]
root = Path(project)
original = Path.unlink
def late_edit(self, *args, **kwargs):
    original(self, *args, **kwargs)
    if self == root / ".aek/ENTRY.md":
        (root / "AGENTS.md").write_bytes(b"Late owner change\n")
Path.unlink = late_edit
sys.argv[:] = [script, "recover-interrupted", project]
runpy.run_path(script, run_name="__main__")
"""
        result = subprocess.run([sys.executable, "-IB", "-c", child, str(AEK), str(root)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("changed during rollback", result.stdout)
        self.assertEqual(owner.read_bytes(), b"Late owner change\n")
        self.assertFalse(entry.exists())
        self.assertTrue((root / ".aek-transaction/record.json").exists())
        # The owner has inspected the divergence and restored the known
        # staged bytes. An explicit retry can finish the interrupted rollback.
        owner.write_bytes(staged_owner)
        self.assertEqual(self.shell(AEK, "recover-interrupted", root)["outcome"], "rolled_back")
        self.assertEqual(snapshot(root), old)

    def test_project_uninstall_death_recovers_owner_file_and_pin(self):
        root = self.root / "project"
        root.mkdir()
        self.shell(AEK, "install", root)
        old = snapshot(root)
        self.interrupted(AEK, "unlink:" + str(root / "AGENTS.md"), "hard", "uninstall", root)
        self.assertEqual(self.shell(AEK, "recover-interrupted", root)["outcome"], "rolled_back")
        self.assertEqual(snapshot(root), old)
        self.assertEqual(self.shell(AEK, "audit", root)["static_validation"], "pass")

    def test_global_soft_interrupt_after_backup_rename_preserves_receipt(self):
        base = self.root / "skills"
        self.shell(INSTALLER, "--skills-dir", base)
        target = base / "agent-engineering-kit"
        (target / "core/workflow.py").unlink()
        old = snapshot(base)
        self.interrupted(INSTALLER, "skill-backup", "soft", "--skills-dir", base, "--repair")
        self.assertEqual(snapshot(base), old)
        self.assertTrue((target / RECEIPT).is_file())
        self.assertEqual(self.shell(INSTALLER, "--skills-dir", base, "--repair")["status"], "repaired")

    def test_global_death_before_and_after_removal_commit(self):
        base = self.root / "skills"
        self.shell(INSTALLER, "--skills-dir", base)
        old = snapshot(base)
        self.interrupted(INSTALLER, "skill-backup", "hard", "--skills-dir", base, "--uninstall")
        pending = snapshot(base)
        result = self.shell(INSTALLER, "--skills-dir", base, expected=2, stderr=True)
        self.assertIn("--recover-interrupted", result["error"])
        self.assertEqual(snapshot(base), pending)
        self.assertEqual(self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted")["outcome"], "rolled_back")
        self.assertEqual(snapshot(base), old)
        self.interrupted(INSTALLER, "commit", "hard", "--skills-dir", base, "--uninstall")
        self.assertEqual(self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted")["outcome"], "committed")
        self.assertEqual(list(base.iterdir()), [])

    def test_global_recovery_preserves_backup_if_destination_is_replaced_with_identical_bytes(self):
        base = self.root / "skills"
        self.shell(INSTALLER, "--skills-dir", base)
        target = base / "agent-engineering-kit"
        (target / "core/workflow.py").unlink()
        self.interrupted(INSTALLER, "commit", "hard", "--skills-dir", base, "--repair")
        checked = snapshot(target)
        moved = self.root / "moved"
        target.rename(moved)
        shutil.copytree(moved, target)
        self.assertEqual(snapshot(target), checked)
        pending = snapshot(base)
        verdict = self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted", expected=2, stderr=True)
        self.assertIn("changed outside the transaction", verdict["error"])
        self.assertEqual(snapshot(base), pending)
        self.assertTrue((base / ".aek-skill-transaction/previous").is_dir())

    def test_global_death_during_committed_backup_cleanup_can_resume(self):
        base = self.root / "skills"
        self.shell(INSTALLER, "--skills-dir", base)
        self.interrupted(INSTALLER, "skill-cleanup", "hard", "--skills-dir", base, "--uninstall")
        previous = base / ".aek-skill-transaction/previous"
        self.assertTrue(previous.is_dir())
        self.assertFalse((previous / "SKILL.md").exists())
        self.assertEqual(self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted")["outcome"], "committed")
        self.assertEqual(list(base.iterdir()), [])

    def test_global_readonly_installation_refuses_before_moving_the_skill(self):
        base = self.root / "skills"
        self.shell(INSTALLER, "--skills-dir", base)
        target = base / "agent-engineering-kit"
        blocked = target / ("core" if os.name == "posix" else "SKILL.md")
        original_mode = stat.S_IMODE(blocked.stat().st_mode)
        blocked.chmod(0o555 if blocked.is_dir() else 0o444)
        before = snapshot(base)
        try:
            result = self.shell(INSTALLER, "--skills-dir", base, "--uninstall", expected=2, stderr=True)
            self.assertIn("Skill cleanup requires", result["error"])
            self.assertEqual(snapshot(base), before)
            self.assertEqual(self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted")["outcome"],
                             "unchanged")
        finally:
            if blocked.exists():
                blocked.chmod(original_mode)
            leftover = base / ".aek-skill-transaction/previous" / blocked.name
            if leftover.exists():
                leftover.chmod(original_mode)
        self.shell(INSTALLER, "--skills-dir", base, "--uninstall")
        self.assertEqual(list(base.iterdir()), [])

    def test_global_readonly_source_copy_refuses_before_staging(self):
        kit = self.root / "kit"
        source = kit / "skills/agent-engineering-kit"
        shutil.copytree(CORE.parent, source, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        installer = kit / "scripts/install_skill.py"
        installer.parent.mkdir()
        shutil.copy2(INSTALLER, installer)
        base = self.root / "skills"
        base.mkdir()
        blocked = source / ("core" if os.name == "posix" else "SKILL.md")
        original_mode = stat.S_IMODE(blocked.stat().st_mode)
        blocked.chmod(0o555 if blocked.is_dir() else 0o444)
        try:
            result = self.shell(installer, "--skills-dir", base, expected=2, stderr=True)
            self.assertIn("Skill cleanup requires", result["error"])
            self.assertEqual(list(base.iterdir()), [])
        finally:
            blocked.chmod(original_mode)
            installed = base / "agent-engineering-kit" / blocked.name
            if installed.exists():
                installed.chmod(original_mode)
        self.assertEqual(self.shell(installer, "--skills-dir", base)["status"], "installed")
        self.shell(installer, "--skills-dir", base, "--uninstall")

    def test_global_recovery_of_legacy_readonly_committed_backup(self):
        base = self.root / "skills"
        self.shell(INSTALLER, "--skills-dir", base)
        self.interrupted(INSTALLER, "commit", "hard", "--skills-dir", base, "--uninstall")
        journal = base / ".aek-skill-transaction"
        backup = journal / "previous"
        blocked = backup / ("core" if os.name == "posix" else "SKILL.md")
        original_mode = stat.S_IMODE(blocked.stat().st_mode)
        try:
            if os.name == "posix":
                # Legacy installer could commit with an unwritable directory.
                record = journal / "record.json"
                payload = json.loads(record.read_bytes())
                payload["before"]["core"] = 0o555
                record.write_text(json.dumps(payload), encoding="utf-8")
            blocked.chmod(0o555 if blocked.is_dir() else 0o444)
            before = snapshot(base)
            result = self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted", expected=2, stderr=True)
            self.assertIn("Skill cleanup requires", result["error"])
            self.assertEqual(snapshot(base), before)
            if os.name == "posix":
                blocked.chmod(0o754)
                result = self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted", expected=2, stderr=True)
                self.assertIn("Skill transaction data changed", result["error"])
            blocked.chmod(0o755 if blocked.is_dir() else original_mode)
            foreign = backup / "outside-operation.txt"
            foreign.write_bytes(b"Owner evidence\n")
            result = self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted", expected=2, stderr=True)
            self.assertIn("Skill transaction data changed", result["error"])
            self.assertEqual(foreign.read_bytes(), b"Owner evidence\n")
            foreign.unlink()
            self.assertEqual(self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted")["outcome"],
                             "committed")
            self.assertEqual(self.shell(INSTALLER, "--skills-dir", base, "--recover-interrupted")["outcome"],
                             "unchanged")
        finally:
            if blocked.exists():
                blocked.chmod(original_mode)

    def test_project_pin_guard_is_isolated_and_released_after_owner_death(self):
        project = self.project("primary")
        independent = self.project("independent")
        self.shell(AEK, "install", project)
        self.shell(AEK, "install", independent)
        alias = project.with_name("PRIMARY")
        if not alias.exists() or not alias.samefile(project):
            alias = independent / ".." / project.name
        before = snapshot(project)
        ready = self.root / "pin-guard-ready"
        child = """
import runpy, sys, time
from pathlib import Path

entry, root, ready = sys.argv[1:]
api = runpy.run_path(entry)
with api["locked_pin"](Path(root)):
    Path(ready).write_text("held")
    time.sleep(45)
"""
        arguments = [sys.executable, "-IB", "-c", child, str(AEK), str(project), str(ready)]
        active = subprocess.Popen(arguments, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(active.stdout.close)
        self.addCleanup(active.stderr.close)
        try:
            deadline = time.monotonic() + 8
            while not ready.exists() and active.poll() is None and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(ready.is_file())
            preview = self.shell(AEK, "upgrade", alias, "--preview")
            self.assertEqual(preview["changes"], [])
            self.assertEqual(snapshot(project), before)
            if os.name == "nt":
                # A non-cooperating owner can replace the pin while the Windows
                # guard continues to protect the same physical project.
                pin = project / ".aek/state.json"
                replacement = self.root / "owner-pin"
                replacement.write_bytes(pin.read_bytes())
                os.replace(replacement, pin)
            busy = self.shell(AEK, "uninstall", alias, expected=2)
            self.assertIn("pin is busy", busy["error"])
            self.assertEqual(snapshot(project), before)
            self.assertEqual(self.shell(AEK, "uninstall", independent)["status"], "uninstalled")
        finally:
            if active.poll() is None:
                active.kill()
            active.communicate(timeout=5)
        self.assertEqual(self.shell(AEK, "uninstall", alias)["status"], "uninstalled")

    def test_two_projects_share_live_lock_and_recovery_of_same_physical_source(self):
        shared = self.root / "Shared"
        trusted = self.root / "trusted"
        shutil.copytree(CORE, shared, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copytree(shared, trusted)
        a = self.project("first")
        (self.root / "nested").mkdir()
        b = self.root / "nested/second"
        b.mkdir()
        self.shell(AEK, "install", a, "--strategy", "linked", "--source", "../Shared")
        alias = shared.with_name("shared")
        linked_path = "../../shared" if alias.exists() and alias.samefile(shared) else "../../Shared"
        self.shell(AEK, "install", b, "--strategy", "linked", "--source", linked_path)
        old_a, old_b = snapshot(a), snapshot(b)
        missing = shared / "workflow.py"
        missing.unlink()
        old_source = snapshot(shared)
        incomplete = self.shell(AEK, "audit", b, expected=2)
        self.assertEqual([item for item in incomplete["errors"] if "Runtime dependency missing" in item],
                         ["Runtime dependency missing: workflow.py"])
        proof = self.root / "pulse"
        arguments = [sys.executable, "-IB", "-c", CHILD, str(AEK), str(missing), "pause", str(proof),
                     "restore", str(a), "--source", "../trusted", "--allow-linked-write"]
        active = subprocess.Popen(arguments, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(active.stdout.close)
        self.addCleanup(active.stderr.close)
        try:
            deadline = time.monotonic() + 8
            while not proof.exists() and active.poll() is None and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(proof.is_file())
            error = self.shell(AEK, "recover-interrupted", b, "--allow-linked-write", expected=2)
            self.assertIn("busy", error["error"])
            error = self.shell(AEK, "uninstall", a, expected=2)
            self.assertIn("pin is busy", error["error"])
            self.assertEqual(snapshot(a), old_a)
            self.assertEqual(snapshot(b), old_b)
        finally:
            if active.poll() is None:
                active.kill()
            active.communicate(timeout=5)
        self.assertTrue(missing.is_file())
        self.assertEqual(snapshot(a), old_a)
        self.assertEqual(snapshot(b), old_b)
        interrupted_source = snapshot(shared)
        pending = self.shell(AEK, "audit", b, expected=2)
        self.assertEqual(len(pending["errors"]), 1)
        self.assertIn("Unfinished AEK transaction", pending["errors"][0])
        overview = self.shell(AEK, "overview", b, expected=1)
        self.assertEqual(overview["status"], "partial")
        self.assertEqual(overview["projects"][0]["integrity_findings"], pending["errors"])
        self.assertEqual(overview["projects"][0]["linked_source"], "unavailable")
        self.assertEqual(snapshot(shared), interrupted_source)
        blocked = self.shell(AEK, "restore", b, "--source", "../../trusted", "--allow-linked-write", expected=2)
        self.assertIn("Unfinished AEK transaction", blocked["error"])
        denied = self.shell(AEK, "recover-interrupted", b, expected=2)
        self.assertIn("--allow-linked-write", denied["error"])
        self.assertEqual(self.shell(AEK, "recover-interrupted", b, "--allow-linked-write")["outcome"], "rolled_back")
        self.assertEqual(snapshot(shared), old_source)
        self.assertEqual(snapshot(a), old_a)
        self.assertEqual(snapshot(b), old_b)
        self.shell(AEK, "restore", b, "--source", "../../trusted", "--allow-linked-write")
        self.assertEqual(self.shell(AEK, "audit", a)["static_validation"], "pass")
        self.assertEqual(self.shell(AEK, "audit", b)["static_validation"], "pass")
        self.check_cold_linked_alias()

    def check_cold_linked_alias(self):
        area = self.root / "cold"
        shared = area / "Shared/Core"
        trusted = area / "exact"
        shared.parent.mkdir(parents=True)
        shutil.copytree(CORE, shared, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copytree(shared, trusted)
        a = area / "project-a"
        b = area / "project-b"
        a.mkdir()
        b.mkdir()
        alias = area / "shared/core"
        alternate = alias.exists() and alias.samefile(shared)
        self.shell(AEK, "install", a, "--strategy", "linked", "--source", "../Shared/Core")
        self.shell(AEK, "install", b, "--strategy", "linked", "--source",
                   "../shared/core" if alternate else "../Shared/Core")
        if os.name == "posix":
            (a / ".aek/state.json").chmod(0o400)
            (b / ".aek/state.json").chmod(0o400)
        old_a, old_b = snapshot(a), snapshot(b)
        saved = area / "saved"
        shared.parent.rename(saved)
        self.interrupted(AEK, shared / "CONTRACT.md", "hard",
                         "restore", a, "--source", "../exact", "--allow-linked-write")
        if alternate:
            self.assertTrue(alias.samefile(shared))

        # A replacement with the same bytes is a different physical directory.
        original = area / "partial"
        shared.rename(original)
        shutil.copytree(original, shared)
        replacement = snapshot(shared)
        denied = self.shell(AEK, "recover-interrupted", b, "--allow-linked-write", expected=2)
        self.assertIn("Physical transaction directory changed", denied["error"])
        self.assertEqual(snapshot(shared), replacement)
        shutil.rmtree(shared)
        original.rename(shared)

        self.assertEqual(self.shell(AEK, "recover-interrupted", b, "--allow-linked-write")["outcome"], "rolled_back")
        self.assertFalse(shared.parent.exists())
        self.assertEqual(snapshot(a), old_a)
        self.assertEqual(snapshot(b), old_b)
        self.assertEqual(self.shell(AEK, "recover-interrupted", b, "--allow-linked-write")["status"], "unchanged")

    def test_linked_restore_rolls_back_if_local_pin_is_changed_outside_aek(self):
        shared = self.root / "shared"
        trusted = self.root / "trusted"
        shutil.copytree(CORE, shared, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copytree(shared, trusted)
        root = self.project("project")
        self.shell(AEK, "install", root, "--strategy", "linked", "--source", "../shared")
        missing = shared / "workflow.py"
        missing.unlink()
        old_source = snapshot(shared)
        proof = self.root / "pulse"
        arguments = [sys.executable, "-IB", "-c", CHILD, str(AEK), str(missing), "pause", str(proof),
                     "restore", str(root), "--source", "../trusted", "--allow-linked-write"]
        active = subprocess.Popen(arguments, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 8
            while not proof.exists() and active.poll() is None and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(proof.is_file())
            state_path = root / ".aek/state.json"
            changed_pin = json.loads(state_path.read_bytes())
            changed_pin["source"] = "../trusted"
            replacement = root / ".aek/owner-edit"
            replacement.write_text(json.dumps(changed_pin))
            os.replace(replacement, state_path)
            expected_project = snapshot(root)
            proof.with_suffix(".continue").touch()
            stdout, stderr = active.communicate(timeout=10)
            self.assertEqual(active.returncode, 2, stdout + stderr)
            self.assertIn("Installed pin or local authority changed", stdout)
            self.assertEqual(snapshot(shared), old_source)
            self.assertEqual(snapshot(root), expected_project)
        finally:
            if active.poll() is None:
                active.kill()
            active.communicate(timeout=5)


if __name__ == "__main__":
    unittest.main()
