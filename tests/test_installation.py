"""Installation boundary tests use only synthetic temporary projects."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/agent-engineering-kit/core/aek.py"
spec = importlib.util.spec_from_file_location("aek", SCRIPT)
aek = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aek)

class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.source = self.root / "kit-1"
        self.source.mkdir()
        for name in aek.REQUIRED:
            (self.source / name).write_text("1.0.0\n" if name == "VERSION" else "original " + name + "\n")

    def install(self, **kwargs):
        return aek.install(self.project, source="../kit-1", **kwargs)

    def snapshot(self):
        return {str(p.relative_to(self.project)): p.read_bytes() for p in self.project.rglob("*") if p.is_file()}

    def next_source(self, version="1.1.0"):
        source = self.root / "kit-2"
        source.mkdir()
        for p in self.source.iterdir():
            (source / p.name).write_bytes(p.read_bytes())
        (source / "VERSION").write_text(version + "\n")
        return source

    def test_routed_vendored_pointer_upgrades_and_restores_exact_pin(self):
        (self.source / "VERSION").write_text("0.5.0\n")
        candidate = self.next_source("0.5.1-rc.1")
        entry = self.project / ".aek/ENTRY.md"
        runtime = self.project / ".aek/runtime/ENTRY.md"
        agents = self.project / "AGENTS.md"
        agents.write_text("Existing owner instructions.\n")
        self.install()
        old_entry = entry.read_bytes()
        old_agents = agents.read_bytes()
        self.assertEqual(old_entry, aek.ENTRY)
        self.assertEqual(aek.audit(self.project)["static_validation"], "pass")
        runtime.unlink()
        self.assertEqual(aek.restore(self.project, "../kit-1")["status"], "restored")
        self.assertEqual(entry.read_bytes(), old_entry)

        aek.upgrade(self.project, source="../kit-2")
        current_entry = entry.read_bytes()
        self.assertNotEqual(current_entry, old_entry)
        self.assertEqual(agents.read_bytes(), old_agents)
        self.assertIn(b"runtime/ENTRY.md", current_entry)
        self.assertIn(b"Authority and trust", current_entry)
        self.assertIn(b"runtime/ROUTES.md", current_entry)
        self.assertIn(b"runtime/MODES.md#audit", current_entry)
        self.assertIn(b"runtime/MODES.md#recover-an-unavailable-runtime", current_entry)
        self.assertEqual(aek.audit(self.project)["static_validation"], "pass")
        before = self.snapshot()
        self.assertEqual(aek.install(self.project, source="../kit-2")["status"], "unchanged")
        self.assertEqual(self.snapshot(), before)
        runtime.unlink()
        self.assertEqual(aek.restore(self.project, "../kit-2")["status"], "restored")
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(runtime.read_bytes(), (candidate / "ENTRY.md").read_bytes())

    def test_routed_vendored_pointer_keeps_linked_policy(self):
        self.assertEqual(aek.entry_for("0.5.1-rc.1", "linked"), aek.entry_for("0.5.0", "linked"))

    def test_empty_and_audit_is_read_only(self):
        self.assertEqual(self.install(mode="initialize")["status"], "installed")
        before = self.snapshot()
        report = aek.audit(self.project)
        self.assertEqual(report["static_validation"], "pass")
        self.assertTrue(report["needs_agent_review"])
        self.assertEqual(report["behavioral_validation"], "not_performed")
        self.assertEqual(before, self.snapshot())
        project = json.loads((self.project / ".aek/project.json").read_text())
        self.assertFalse(project["authority"]["publication"])
        self.assertEqual(project["checks"], [])

    def test_existing_agents_preserved_byte_for_byte(self):
        original = b"# Local\r\nNever publish without permission.\r\n"
        (self.project / "AGENTS.md").write_bytes(original)
        installed = self.install()
        self.assertEqual((self.project / "AGENTS.md").read_bytes(),
                         original + aek.block_for(installed["kit_version"]))
        aek.uninstall(self.project)
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), original)

    def test_windows_install_checks_the_project_volume_before_opening_a_writer(self):
        agents = self.project / "AGENTS.md"
        agents.write_bytes(b"# Owner instructions\n")
        before = self.snapshot()
        transactions = aek.transaction_core()
        unsupported = transactions.TransactionError("Windows pin locking requires a known local project volume")
        windows_os = SimpleNamespace(name="nt", path=os.path)
        with patch.object(aek, "os", windows_os), \
                patch.object(transactions, "hold_windows_pin", side_effect=unsupported) as guard, \
                patch.object(transactions, "writer") as writer:
            with self.assertRaisesRegex(aek.Conflict, "known local project volume"):
                self.install()
        guard.assert_called_once_with(self.project)
        writer.assert_not_called()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(list(self.project.iterdir()), [agents])

    def test_generated_marker_follows_source_version(self):
        legacy = "4c87ee649fa18d4433736d7290f65d0d0e0b9e2ca8dc0392bbaecaeb22f688d2"
        current = "ee5af2b6fb4b70af5538c4850925110799a813ecb14bc23ff03388018ae8466c"
        cases = [("0.2.0", legacy), ("0.3.0-rc.0+build.9", legacy),
                 ("0.3.0-rc.1", current), ("0.3.0-rc.1+build.9", current),
                 ("0.3.0", current)]
        for index, (version, expected) in enumerate(cases):
            with self.subTest(version=version):
                target = self.root / ("project-" + str(index))
                target.mkdir()
                (self.source / "VERSION").write_text(version + "\n")
                aek.install(target, source="../kit-1", mode="initialize")
                self.assertEqual(aek.digest((target / "AGENTS.md").read_bytes()), expected)
                self.assertEqual(aek.audit(target)["static_validation"], "pass")

    def test_install_and_uninstall_preserve_existing_agents_permissions(self):
        original = b"# Owner instructions\n"
        for mode in (0o644, 0o600):
            with self.subTest(mode=oct(mode)):
                target = self.root / ("project-" + oct(mode))
                target.mkdir()
                path = target / "AGENTS.md"
                path.write_bytes(original)
                path.chmod(mode)
                aek.install(target, source="../kit-1")
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), mode)
                aek.uninstall(target)
                self.assertEqual(path.read_bytes(), original)
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), mode)
                path.unlink()

    def test_transaction_failure_cleans_temp_and_rolls_back_bytes_and_mode(self):
        modes = (0o751, 0o444) if os.name == "posix" else (0o751,)
        for mode in modes:
            with self.subTest(mode=oct(mode)):
                target = self.root / ("transaction-" + oct(mode))
                target.mkdir()
                path = target / "AGENTS.md"
                path.write_bytes(b"before\n")
                path.chmod(mode)
                replace = os.replace
                writes = []

                def fail_second_replace(source, destination):
                    writes.append(destination)
                    if destination == target / "new/file.txt":
                        raise OSError("simulated replace failure")
                    return replace(source, destination)

                with patch.object(aek.os, "replace", side_effect=fail_second_replace):
                    with self.assertRaisesRegex(OSError, "simulated"):
                        aek.transact(target, {"AGENTS.md": b"after\n", "new/file.txt": b"new\n"})
                self.assertIn(path, writes)
                self.assertIn(target / "new/file.txt", writes)
                self.assertEqual(path.read_bytes(), b"before\n")
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), mode)
                self.assertFalse((target / "new/file.txt").exists())
                self.assertEqual(list(target.iterdir()), [path])

    def test_repeated_install_is_idempotent(self):
        self.install()
        before = self.snapshot()
        self.assertEqual(self.install()["status"], "unchanged")
        self.assertEqual(before, self.snapshot())

    def test_unmanaged_markers_and_directory_conflict_without_mutation(self):
        (self.project / "AGENTS.md").write_bytes(aek.BEGIN)
        before = self.snapshot()
        with self.assertRaises(aek.Conflict):
            self.install()
        self.assertEqual(before, self.snapshot())
        (self.project / "AGENTS.md").unlink()
        (self.project / ".aek").mkdir()
        (self.project / ".aek/private").write_text("local")
        before = self.snapshot()
        with self.assertRaises(aek.Conflict):
            self.install()
        self.assertEqual(before, self.snapshot())

    def test_upgrade_preserves_local_only_edits_and_user_files(self):
        self.install()
        runtime = self.project / ".aek/runtime/CONTRACT.md"
        runtime.write_text("local contract")
        local = self.project / ".aek/local.md"
        local.write_text("local decisions")
        source = self.next_source()
        (source / "ROUTES.md").write_text("new routes")
        aek.upgrade(self.project, source="../kit-2")
        self.assertEqual(runtime.read_text(), "local contract")
        self.assertEqual(local.read_text(), "local decisions")
        self.assertEqual((self.project / ".aek/runtime/ROUTES.md").read_text(), "new routes")
        self.assertEqual(aek.audit(self.project)["static_validation"], "fail")

    def test_upgrade_conflict_is_no_write(self):
        (self.source / "VERSION").write_text("0.2.0\n")
        self.install()
        (self.project / ".aek/runtime/CONTRACT.md").write_text("local")
        source = self.next_source("0.3.0-rc.1")
        (source / "CONTRACT.md").write_text("upstream")
        before = self.snapshot()
        with self.assertRaisesRegex(aek.Conflict, "CONTRACT"):
            aek.upgrade(self.project, source="../kit-2")
        self.assertEqual(before, self.snapshot())

    def test_upgrade_handles_added_deleted_and_locally_deleted_files(self):
        (self.source / "OLD.md").write_text("old")
        (self.source / "LOCAL.md").write_text("local")
        self.install()
        (self.project / ".aek/runtime/LOCAL.md").unlink()
        source = self.next_source()
        (source / "OLD.md").unlink()
        (source / "NEW.md").write_text("new")
        before = self.snapshot()
        preview = aek.upgrade(self.project, source="../kit-2", preview=True)
        self.assertEqual(preview["retained_runtime_changes"], [{"name": "LOCAL.md", "state": "missing"}])
        self.assertEqual(preview["expected_static_validation"], "fail")
        self.assertEqual(before, self.snapshot())
        aek.upgrade(self.project, source="../kit-2")
        self.assertFalse((self.project / ".aek/runtime/OLD.md").exists())
        self.assertFalse((self.project / ".aek/runtime/LOCAL.md").exists())
        self.assertEqual((self.project / ".aek/runtime/NEW.md").read_text(), "new")

    def test_upgrade_requires_exact_restore_of_missing_required_file_without_writes(self):
        source = self.next_source()
        self.install()
        workflow = self.project / ".aek/runtime/workflow.py"
        original = workflow.read_bytes()
        workflow.unlink()
        before = self.snapshot()
        for preview, incoming in ((False, "../kit-1"), (False, "../kit-2"), (True, "../kit-2")):
            with self.subTest(preview=preview, incoming=incoming):
                with patch.object(aek.transaction_core(), "open_lock", side_effect=AssertionError("write attempt")):
                    with self.assertRaisesRegex(aek.Conflict, "workflow.py; restore the exact pin"):
                        aek.upgrade(self.project, source=incoming, preview=preview)
                self.assertEqual(before, self.snapshot())
        self.assertEqual(aek.restore(self.project, source="../kit-1")["static_validation"], "pass")
        self.assertEqual(workflow.read_bytes(), original)
        self.assertEqual(aek.upgrade(self.project, source="../kit-2")["kit_version"],
                         (source / "VERSION").read_text().strip())
        self.assertEqual(aek.audit(self.project)["static_validation"], "pass")
        self.assertEqual(aek.upgrade(self.project, source="../kit-2")["status"], "unchanged")

    def test_preview_fingerprints_local_rules_and_matches_bounded_applied_changes(self):
        self.install()
        source = self.next_source()
        (source / "ROUTES.md").write_text("new routes")
        (self.project / ".aek/runtime/CONTRACT.md").write_text("local contract")
        before = self.snapshot()
        with patch.object(aek.transaction_core(), "open_lock", side_effect=AssertionError("write attempt")):
            first = aek.upgrade(self.project, source="../kit-2", preview=True)
            self.assertEqual(first, aek.upgrade(self.project, source="../kit-2", preview=True))
        self.assertEqual(before, self.snapshot())
        self.assertEqual(first["retained_runtime_changes"], [{"name": "CONTRACT.md", "state": "modified"}])
        (self.project / ".aek/local.md").write_bytes(b"Changed owner authorization\r\n")
        before = self.snapshot()
        with self.assertRaisesRegex(aek.Conflict, "review a new --preview"):
            aek.upgrade(self.project, source="../kit-2", expect_preview=first["preview_id"])
        self.assertEqual(before, self.snapshot())
        second = aek.upgrade(self.project, source="../kit-2", preview=True)
        self.assertNotEqual(first["preview_id"], second["preview_id"])
        actual = aek.upgrade(self.project, source="../kit-2", expect_preview=second["preview_id"])
        self.assertEqual(set(actual["changed"]), {change["path"] for change in second["changes"]})
        self.assertEqual(actual["resulting_static_validation"], "fail")
        self.assertEqual((self.project / ".aek/local.md").read_bytes(), b"Changed owner authorization\r\n")

    def test_overview_compares_explicit_targets_and_preserves_partial_results(self):
        self.install()
        self.next_source()
        empty = self.root / "not-installed"
        empty.mkdir()
        linked = self.root / "linked"
        linked.mkdir()
        shared = self.root / "shared"
        shutil.copytree(self.source, shared)
        aek.install(linked, source="../shared", strategy="linked")
        shared.rename(self.root / "other-source")
        targets = [self.project, empty, linked, self.root / "missing"]
        before = self.snapshot()
        with patch.object(aek.transaction_core(), "open_lock", side_effect=AssertionError("write attempt")):
            result = aek.overview(targets, source="../kit-2")
        self.assertEqual(result["status"], "partial")
        installed, missing, degraded, unavailable = result["projects"]
        self.assertEqual(installed["status"], "installed")
        self.assertEqual(installed["installed_integrity"], "pass")
        self.assertIn("VERSION", {change["path"] for change in installed["comparison"]["runtime_pin_difference"]})
        self.assertEqual(missing["status"], "not_installed")
        self.assertEqual(degraded["linked_source"], "unavailable")
        self.assertEqual(unavailable["status"], "unavailable")
        self.assertEqual(before, self.snapshot())
        for paths, code in ((targets, 1), ([empty], 0), ([targets[-1]], 2)):
            command = [sys.executable, "-IB", str(SCRIPT), "overview", *map(str, paths), "--source", "../kit-2"]
            cli = subprocess.run(command, capture_output=True, text=True, timeout=15)
            self.assertEqual(cli.returncode, code, cli.stdout + cli.stderr)
            self.assertEqual(before, self.snapshot())

    def test_missing_linked_source_is_honest(self):
        self.install(strategy="linked")
        self.source.rename(self.root / "hidden")
        before = self.snapshot()
        self.assertEqual(aek.audit(self.project)["static_validation"], "fail")
        self.assertEqual(before, self.snapshot())

    def test_linked_install_relocates_and_is_pinned(self):
        self.install(strategy="linked")
        state = json.loads((self.project / ".aek/state.json").read_text())
        self.assertEqual(state["source"], "../kit-1")
        self.assertNotIn(str(self.root), json.dumps(state))
        moved = self.root / "moved"
        moved.mkdir()
        self.project.rename(moved / "project")
        self.source.rename(moved / "kit-1")
        self.assertEqual(aek.audit(moved / "project")["static_validation"], "pass")
        (moved / "kit-1/CONTRACT.md").write_text("mutated")
        self.assertEqual(aek.audit(moved / "project")["static_validation"], "fail")

    def test_linked_upgrade_requires_usable_explicit_new_source(self):
        self.install(strategy="linked")
        self.next_source()
        aek.upgrade(self.project, source="../kit-2")
        self.assertEqual(aek.audit(self.project)["static_validation"], "pass")
        (self.root / "kit-2/CONTRACT.md").write_text("unreviewed")
        before = self.snapshot()
        with self.assertRaises(aek.Conflict):
            aek.upgrade(self.project)
        self.assertEqual(before, self.snapshot())

    def test_absolute_source_rejected(self):
        with self.assertRaises(aek.Conflict):
            aek.install(self.project, source=str(self.source))

    def test_symlink_managed_ancestors_and_leaf_rejected(self):
        outside = self.root / "outside"
        outside.mkdir()
        (self.project / ".aek").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(aek.Conflict):
            self.install()
        self.assertEqual(list(outside.iterdir()), [])
        (self.project / ".aek").unlink()
        (self.project / "AGENTS.md").symlink_to(outside / "victim")
        with self.assertRaises(aek.Conflict):
            self.install()
        self.assertFalse((outside / "victim").exists())

    def test_symlink_runtime_ancestor_blocks_upgrade_before_writing(self):
        self.install()
        runtime = self.project / ".aek/runtime"
        runtime.rename(self.root / "runtime")
        runtime.symlink_to(self.root / "runtime", target_is_directory=True)
        self.next_source()
        state = (self.project / ".aek/state.json").read_bytes()
        with self.assertRaises(aek.Conflict):
            aek.upgrade(self.project, source="../kit-2")
        self.assertEqual(state, (self.project / ".aek/state.json").read_bytes())

    def test_changed_entrypoint_blocks_mutations(self):
        self.install()
        (self.project / ".aek/ENTRY.md").write_text("local")
        before = self.snapshot()
        with self.assertRaises(aek.Conflict):
            aek.uninstall(self.project)
        self.assertEqual(before, self.snapshot())

    def test_uninstall_retains_adaptations(self):
        self.install()
        (self.project / ".aek/local.md").write_text("important decision")
        aek.uninstall(self.project)
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.assertFalse((self.project / ".aek/state.json").exists())
        self.assertEqual((self.project / ".aek/local.md").read_text(), "important decision")

    def test_explicit_reuse_after_uninstall_preserves_owner_files_and_adaptations(self):
        for strategy in ("vendored", "linked"):
            with self.subTest(strategy=strategy):
                target = self.root / strategy
                target.mkdir()
                owner = target / "AGENTS.md"
                owner.write_bytes(b"Original owner policy\r\n")
                owner.chmod(0o640)
                aek.install(target, strategy=strategy, source="../kit-1")
                local = target / ".aek/local.md"
                project = target / ".aek/project.json"
                local.write_bytes(b"# Original local decisions\r\n")
                project.write_bytes(b"\n" + project.read_bytes())
                original_adaptations = (local.read_bytes(), project.read_bytes())
                source_snapshot = {path.name: path.read_bytes() for path in self.source.iterdir()}
                aek.uninstall(target)
                with self.assertRaisesRegex(aek.Conflict, "Unmanaged .aek"):
                    aek.install(target, strategy=strategy, source="../kit-1")
                result = aek.install(target, strategy=strategy, source="../kit-1", reuse_adaptations=True)
                self.assertTrue(result["reused_adaptations"])
                self.assertEqual((local.read_bytes(), project.read_bytes()), original_adaptations)
                self.assertTrue(owner.read_bytes().startswith(b"Original owner policy\r\n"))
                self.assertEqual(owner.read_bytes().count(aek.BEGIN), 1)
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(owner.stat().st_mode), 0o640)
                self.assertEqual(aek.audit(target)["static_validation"], "pass")
                with patch.object(aek.transaction_core(), "open_lock", side_effect=AssertionError("write attempt")):
                    self.assertEqual(aek.install(target, strategy=strategy, source="../kit-1",
                                                 reuse_adaptations=True)["status"], "unchanged")
                self.assertEqual(source_snapshot, {path.name: path.read_bytes() for path in self.source.iterdir()})

    def test_reuse_adaptations_rejects_partial_unsupported_and_occupied_layout(self):
        self.install()
        aek.uninstall(self.project)
        project = self.project / ".aek/project.json"
        local = self.project / ".aek/local.md"
        project_bytes = project.read_bytes()
        local_bytes = local.read_bytes()
        local.unlink()
        before = self.snapshot()
        with self.assertRaisesRegex(aek.Conflict, "Local adaptation file is missing"):
            self.install(reuse_adaptations=True)
        self.assertEqual(before, self.snapshot())
        local.write_bytes(local_bytes)
        project.write_bytes(project_bytes.replace(b'"schema_version": 1', b'"schema_version": 99'))
        before = self.snapshot()
        with self.assertRaisesRegex(aek.Conflict, "adaptation schema"):
            self.install(reuse_adaptations=True)
        self.assertEqual(before, self.snapshot())
        project.write_bytes(project_bytes)
        (self.project / ".aek/runtime/owner.md").write_bytes(b"Owner file\n")
        before = self.snapshot()
        with self.assertRaisesRegex(aek.Conflict, "Unmanaged .aek content"):
            self.install(reuse_adaptations=True)
        self.assertEqual(before, self.snapshot())

    def test_linked_upgrade_preserves_active_adaptation_by_conflicting(self):
        self.install(strategy="linked")
        new = self.next_source()
        (self.source / "CONTRACT.md").write_text("local adaptation")
        (new / "CONTRACT.md").write_text("upstream change")
        before = self.snapshot()
        with self.assertRaisesRegex(aek.Conflict, "adaptations"):
            aek.upgrade(self.project, source="../kit-2")
        self.assertEqual(before, self.snapshot())

    def test_linked_upgrade_rejects_nonoverlap_without_changing_shared_sources(self):
        (self.source / "VERSION").write_text("0.2.0\n")
        self.install(strategy="linked")
        incoming = self.next_source("0.3.0-rc.1")
        # The incoming release changes VERSION only; the old linked source has a
        # project-specific ROUTES edit that is absent from the new source.
        (self.source / "ROUTES.md").write_bytes(
            (self.source / "ROUTES.md").read_bytes() + b"\nOwner route adaptation\n")
        project_before = self.snapshot()

        def source_snapshot(source):
            return {p.relative_to(source).as_posix(): p.read_bytes()
                    for p in source.rglob("*") if p.is_file()}

        old_before = source_snapshot(self.source)
        incoming_before = source_snapshot(incoming)
        with self.assertRaisesRegex(aek.Conflict, "ROUTES.md"):
            aek.upgrade(self.project, source="../kit-2")
        self.assertEqual(project_before, self.snapshot())
        self.assertEqual(old_before, source_snapshot(self.source))
        self.assertEqual(incoming_before, source_snapshot(incoming))

    def test_same_version_changed_source_is_not_unchanged(self):
        self.install()
        (self.source / "CONTRACT.md").write_text("changed without new version")
        before = self.snapshot()
        with self.assertRaises(aek.Conflict):
            self.install()
        self.assertEqual(before, self.snapshot())

    def test_untracked_runtime_is_not_silently_valid(self):
        self.install()
        (self.project / ".aek/runtime/UNTRACKED.md").write_text("extra instructions")
        self.assertEqual(aek.audit(self.project)["static_validation"], "fail")

    def evidence(self):
        self.evidence_path = self.root / "evidence.json"
        self.required_path = self.root / "required.json"
        self.required_path.write_text(json.dumps(["one", "two"]))
        return {"command": "test", "environment": "synthetic fixture", "revision": "abc", "result": "passed",
                "tests": {"total": 2, "passed": 2, "failed": 0, "skipped": 0,
                          "completed_ids": ["one", "two"], "skipped_ids": [],
                          "expected_failure_ids": [], "unexpected_success_ids": []}}

    def verify(self, value):
        self.evidence_path.write_text(json.dumps(value))
        return aek.check_evidence(self.evidence_path, self.required_path)

    def test_evidence_accepts_only_exact_executed_cases(self):
        value = self.evidence()
        self.assertEqual(self.verify(value)["executed"], 2)
        for ids in (["one"], ["one", "replacement"], ["one", "one", "two"], []):
            value = self.evidence()
            value["tests"]["completed_ids"] = ids
            with self.subTest(ids=ids), self.assertRaises(aek.Conflict):
                self.verify(value)

    def test_evidence_rejects_zero_skipped_false_counts_and_failures(self):
        for counts in ({"total": 0, "passed": 0, "failed": 0, "skipped": 0},
                       {"total": 2, "passed": 0, "failed": 0, "skipped": 2},
                       {"total": 2, "passed": 1, "failed": 1, "skipped": 0},
                       {"total": 9, "passed": 2, "failed": 0, "skipped": 0},
                       {"total": 2, "passed": True, "failed": 0, "skipped": 0}):
            value = self.evidence()
            value["tests"].update(counts)
            with self.subTest(counts=counts), self.assertRaises(aek.Conflict):
                self.verify(value)

    def test_evidence_rejects_expected_failures_skipped_cases_and_missing_context(self):
        for key in ("skipped_ids", "expected_failure_ids", "unexpected_success_ids"):
            value = self.evidence()
            value["tests"][key] = ["one"]
            with self.subTest(key=key), self.assertRaises(aek.Conflict):
                self.verify(value)
        value = self.evidence()
        del value["environment"]
        with self.assertRaises(aek.Conflict):
            self.verify(value)

if __name__ == "__main__":
    unittest.main()
