"""Pinned updates and explicit recovery, using isolated synthetic projects."""
import hashlib
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills/agent-engineering-kit/core"
SCRIPT = ROOT / "skills/agent-engineering-kit/core/aek.py"
spec = importlib.util.spec_from_file_location("recovery_aek", SCRIPT)
aek = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aek)


class VersionTests(unittest.TestCase):
    def test_semver_precedence_numeric_prerelease_and_build_metadata(self):
        ordered = ["0.9.9", "1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta",
                   "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-rc.1",
                   "1.0.0", "1.0.1", "1.1.0", "2.0.0"]
        for left, right in zip(ordered, ordered[1:]):
            with self.subTest(left=left, right=right):
                self.assertLess(aek.parse_version(left), aek.parse_version(right))
        self.assertEqual(aek.parse_version("1.0.0+build.7"), aek.parse_version("1.0.0+other.8"))
        self.assertEqual(aek.parse_version("1.0.0+build.7"), aek.parse_version("1.0.0"))
        self.assertEqual(aek.parse_version("1.0.0-rc.2+build.7"), aek.parse_version("1.0.0-rc.2"))
        aek.parse_version("1.0.0-alpha-1+build-2.003")

    def test_semver_rejects_invalid_and_non_ascii_versions(self):
        invalid = [None, True, 1, {}, [], "", "v1.0.0", "1.0", "01.0.0", "1.01.0",
                   "1.0.01", "1.0.0-01", "1.0.0-alpha..1", "1.0.0-", "1.0.0+",
                   "1.0.0+build..2", "١.0.0", "1.0.0-١", " 1.0.0", "1.0.0\n"]
        for version in invalid:
            with self.subTest(version=version), self.assertRaises(aek.Conflict):
                aek.parse_version(version)


class UpgradeRecoveryTests(unittest.TestCase):
    previous_pins = ("1.0.0", "1.1.0", "1.1.0+build", "1.2.0", "1.99.99")
    next_major_pins = ("2.0.0-0", "2.0.0-rc.1", "2.0.0")
    migrations = tuple(product(("1.0.0", "1.1.0"), next_major_pins, ("vendored", "linked")))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.source = self.root / "kit-1"
        self.source.mkdir()
        required = aek.REQUIRED
        for name in required:
            (self.source / name).write_text("1.0.0\n" if name == "VERSION" else "original " + name + "\n")
        self.sequence = 0

    def install(self, strategy="vendored"):
        return aek.install(self.project, source="../kit-1", strategy=strategy)

    def incoming(self, version="1.1.0", *, template=None):
        self.sequence += 1
        source = self.root / ("incoming-" + str(self.sequence))
        shutil.copytree(template or self.source, source, ignore=shutil.ignore_patterns("__pycache__"))
        (source / "VERSION").write_text(version + "\n")
        return source

    def snapshot(self, root=None):
        root = root or self.project
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def relative(self, source):
        return "../" + source.name

    def conflict_without_writes(self, action, root=None):
        before = self.snapshot(root)
        with self.assertRaises(aek.Conflict):
            action()
        self.assertEqual(before, self.snapshot(root))

    def test_installed_entries_change_at_first_major_prerelease(self):
        # SHA-256 of fresh installations by the v1.1.0 tag, independent of this installer.
        original_block = "939d71c8cd303123a118d7dcbc28e04250b7401d8b65f0ef7d89668eb50faa5f"
        original_entry = {
            "vendored": "f5d3b4bd467b7ac9501aa94197d44734f6208f91a231cdc0400e0b3d362d53d5",
            "linked": "401085b9ee13d752976ed9df5652da0aadcd607859a5da8a3ca6335c8650f731",
        }
        # Compare unreleased versions to the first prerelease. The workflow
        # installation tests execute the instructions from that installation.
        first_prerelease = {}
        for version in self.previous_pins + self.next_major_pins:
            source = self.incoming(version, template=CORE)
            for strategy in ("vendored", "linked"):
                with self.subTest(version=version, strategy=strategy):
                    target = self.root / (strategy + "-" + version)
                    target.mkdir()
                    aek.install(target, source=self.relative(source), strategy=strategy)
                    block = (target / "AGENTS.md").read_bytes()
                    entry = (target / ".aek/ENTRY.md").read_bytes()
                    if version in self.previous_pins:
                        self.assertEqual(hashlib.sha256(block).hexdigest(), original_block)
                        self.assertEqual(hashlib.sha256(entry).hexdigest(), original_entry[strategy])
                        continue
                    if version == "2.0.0-0":
                        first_prerelease[strategy] = (block, entry)
                    else:
                        self.assertEqual((block, entry), first_prerelease[strategy])
                    self.assertNotEqual(hashlib.sha256(block).hexdigest(), original_block)
                    self.assertNotEqual(hashlib.sha256(entry).hexdigest(), original_entry[strategy])

    def install_with_local_rules(self, name, source, strategy):
        project = self.root / name
        project.mkdir()
        prefix = b"# Owner rules\r\nKeep this line.\n"
        suffix = b"\r\nOwner rules after the managed block.\n"
        owner = {"AGENTS.md": prefix, "product.dat": b"\x00data\r\n\xff"}
        for path, data in owner.items():
            (project / path).write_bytes(data)
        result = aek.install(project, source=self.relative(source), strategy=strategy)
        self.assertEqual(result["status"], "installed")
        agents = project / "AGENTS.md"
        self.assertTrue(agents.read_bytes().startswith(prefix + b"\n<!-- AEK:BEGIN -->\n"))
        self.assertTrue(agents.read_bytes().endswith(b"<!-- AEK:END -->\n"))
        agents.write_bytes(agents.read_bytes() + suffix)
        owner["AGENTS.md"] += suffix
        settings = json.loads((project / ".aek/project.json").read_bytes())
        settings["project"]["summary"] = "Owner adaptation"
        owner[".aek/project.json"] = json.dumps(settings).encode()
        owner[".aek/local.md"] = b"# Local decisions\r\nPreserve the order.\r\n"
        for path in (".aek/project.json", ".aek/local.md"):
            (project / path).write_bytes(owner[path])
        return project, owner

    def test_pinned_entry_lifecycle_preserves_owner_files_and_runtime(self):
        for version in self.previous_pins + self.next_major_pins:
            pin = self.incoming(version, template=CORE)
            original = self.snapshot(pin)
            for strategy in ("vendored", "linked"):
                with self.subTest(version=version, strategy=strategy):
                    project, owner = self.install_with_local_rules(strategy + "-" + version, pin, strategy)
                    self.check_pin_lifecycle(project, owner, strategy, version, pin, original)

    def check_pin_lifecycle(self, project, owner, strategy, version, pin, original):
        linked = strategy == "linked"
        trusted = self.incoming(version, template=CORE)
        self.assertEqual(json.loads((project / ".aek/state.json").read_bytes()), {
            "schema_version": 1, "mode": "adopt", "agents_created": False,
            "kit_version": version, "strategy": strategy, "source": self.relative(pin) if linked else None,
            "baselines": {name: hashlib.sha256(data).hexdigest() for name, data in original.items()},
        })
        before = self.snapshot(self.root)
        self.assertEqual(aek.audit(project)["static_validation"], "pass")
        repeat = aek.install(project, source=self.relative(pin), strategy=strategy)
        self.assertEqual(repeat["status"], "unchanged")
        self.assertEqual(self.snapshot(self.root), before)

        runtime = pin if linked else project / ".aek/runtime"
        self.assertEqual(self.snapshot(runtime), original)
        (runtime / "ENTRY.md").unlink()
        self.assertEqual(aek.audit(project)["static_validation"], "fail")
        if linked:
            self.conflict_without_writes(
                lambda: aek.restore(project, source=self.relative(trusted)), self.root)
        restored = aek.restore(project, source=self.relative(trusted), allow_linked_write=linked)
        self.assertEqual(restored["status"], "restored")
        self.assertEqual(restored["changed"], ["ENTRY.md"])
        self.assertEqual(self.snapshot(self.root), before)
        self.assertEqual(aek.audit(project)["static_validation"], "pass")
        self.assertEqual(aek.uninstall(project)["status"], "uninstalled")
        self.assertEqual(self.snapshot(project), owner)
        self.assertEqual(self.snapshot(pin), original)
        self.assertEqual(self.snapshot(trusted), original)

    def test_major_entry_upgrade_matches_fresh_install_and_reviewed_preview(self):
        for previous, version, strategy in self.migrations:
            with self.subTest(previous=previous, version=version, strategy=strategy):
                # Synthetic old files force a change to every runtime file in the real target kit.
                old = self.incoming(previous)
                new = self.incoming(version, template=CORE)
                original = self.snapshot(new)
                name = f"{strategy}-{previous}-{version}"
                project, owner = self.install_with_local_rules(name, old, strategy)
                fresh, _ = self.install_with_local_rules("fresh-" + name, new, strategy)
                before = self.snapshot(self.root)

                def upgrade(*flags, error=None):
                    if error:
                        unchanged = self.snapshot(self.root)
                    result = subprocess.run(
                        [sys.executable, "-IB", str(new / "aek.py"), "upgrade", str(project),
                         "--source", self.relative(new), *flags],
                        cwd=self.root, capture_output=True, text=True, timeout=30,
                    )
                    self.assertEqual(result.returncode, 2 if error else 0, result.stdout + result.stderr)
                    report = json.loads(result.stdout)
                    if error:
                        self.assertIn(error, report["error"])
                        self.assertEqual(self.snapshot(self.root), unchanged)
                    return report

                upgrade(error="--allow-major")
                preview = upgrade("--allow-major", "--preview")
                self.assertEqual(preview["status"], "preview")
                self.assertEqual(self.snapshot(self.root), before)
                expected = {"AGENTS.md", ".aek/state.json", ".aek/ENTRY.md"}
                if strategy == "vendored":
                    expected.update(".aek/runtime/" + filename for filename in original)
                self.assertCountEqual([row["path"] for row in preview["changes"]], expected)
                after = before.copy()
                for row in preview["changes"]:
                    path = row["path"]
                    self.assertEqual(row["action"], "modified")
                    key = f"{project.name}/{path}"
                    after[key] = before[f"{fresh.name}/{path}"]
                    self.assertNotEqual(before[key], after[key])
                    self.assertEqual(row["before_sha256"], hashlib.sha256(before[key]).hexdigest())
                    self.assertEqual(row["after_sha256"], hashlib.sha256(after[key]).hexdigest())

                upgrade("--allow-major", "--expect-preview", "0" * 64, error="preview")
                approved = ("--allow-major", "--expect-preview", preview["preview_id"])
                # Both replacements are valid in a fresh installation, but
                # neither belongs to the reviewed source pin.
                for path, error in (("AGENTS.md", "AGENTS.md AEK block"), (".aek/ENTRY.md", "entrypoint")):
                    installed = (project / path).read_bytes()
                    (project / path).write_bytes((fresh / path).read_bytes())
                    upgrade(*approved, error=error)
                    (project / path).write_bytes(installed)

                runtime = old if strategy == "linked" else project / ".aek/runtime"
                rules = runtime / "CONTRACT.md"
                saved = rules.read_bytes()
                rules.write_bytes(saved + b"Local decision.\n")
                upgrade(*approved, error="CONTRACT.md")
                rules.write_bytes(saved)

                applied = upgrade(*approved)
                self.assertEqual(applied["status"], "upgraded")
                self.assertCountEqual(applied["changed"], expected)
                self.assertEqual(self.snapshot(self.root), after)
                self.assertEqual(self.snapshot(project), self.snapshot(fresh))
                self.assertEqual(upgrade()["status"], "unchanged")
                self.assertEqual(self.snapshot(self.root), after)
                self.check_pin_lifecycle(project, owner, strategy, version, new, original)

    def test_entry_from_other_major_blocks_all_writes_in_both_directions(self):
        incoming = self.incoming("2.0.1", template=CORE)
        for previous, version, strategy in self.migrations:
            with self.subTest(previous=previous, version=version, strategy=strategy):
                old = self.incoming(previous)
                new = self.incoming(version, template=CORE)
                name = f"{strategy}-{previous}-{version}"
                earlier, _ = self.install_with_local_rules("old-" + name, old, strategy)
                current, _ = self.install_with_local_rules("new-" + name, new, strategy)
                for path in (".aek/ENTRY.md", "AGENTS.md"):
                    old_entry = (earlier / path).read_bytes()
                    new_entry = (current / path).read_bytes()
                    self.assertNotEqual(old_entry, new_entry)
                    self.check_wrong_entry(earlier, old, strategy, path, new_entry, incoming)
                    self.check_wrong_entry(current, new, strategy, path, old_entry, incoming)

    def check_wrong_entry(self, project, pin, strategy, path, other, incoming):
        with self.subTest(project=project.name, path=path):
            trusted = self.incoming((pin / "VERSION").read_text().strip(), template=pin)
            pointer = project / path
            original = pointer.read_bytes()
            self.assertEqual(aek.audit(project)["static_validation"], "pass")
            pointer.write_bytes(other)
            before = self.snapshot(self.root)
            report = aek.audit(project)
            self.assertEqual(report["static_validation"], "fail")
            if path == "AGENTS.md":
                self.assertEqual(len(report["errors"]), 1)
                self.assertIn("AGENTS.md AEK block", report["errors"][0])
                conflict = r"AGENTS\.md AEK block"
            else:
                self.assertEqual(report["errors"], ["Installed entrypoint is missing or changed"])
                conflict = "entrypoint"
            self.assertEqual(self.snapshot(self.root), before)
            actions = {
                "install": lambda: aek.install(project, strategy=strategy, source=self.relative(pin)),
                "upgrade": lambda: aek.upgrade(project, source=self.relative(incoming), allow_major=True),
                "restore": lambda: aek.restore(project, source=self.relative(trusted), allow_linked_write=True),
                "uninstall": lambda: aek.uninstall(project),
            }
            for name, action in actions.items():
                with self.subTest(action=name), patch.object(aek, "transact", wraps=aek.transact) as transaction:
                    with self.assertRaisesRegex(aek.Conflict, "reconciliation" if name == "install" else conflict):
                        action()
                    transaction.assert_not_called()
                    self.assertEqual(self.snapshot(self.root), before)
            pointer.write_bytes(original)
            self.assertEqual(aek.audit(project)["static_validation"], "pass")

    def test_rc4_bootstrap_upgrade_orders_instruction_reads_and_preserves_owner_files(self):
        candidate = self.incoming("1.0.0-rc.4")
        previous_entry_sha = {
            "vendored": "7fa33780d61937bef180b5cf1d7ecc20d253465282b7d48e8255421c077c6908",
            "linked": "878c1159bc8cc70c125c020ff4f803a5fd88f6c9810a6831f204a9a507d04f06",
        }
        previous_block_sha = "dad5d1e75a37a055352ec47cdc4a4c2acc2f4f07cd21816b2297410ddee42fdd"
        owner = b"# Owner instructions\r\nKeep this rule.\r\n"
        for strategy in ("vendored", "linked"):
            for revision in (1, 2, 3):
                with self.subTest(strategy=strategy, revision=revision):
                    target = self.root / (strategy + "-" + str(revision))
                    target.mkdir()
                    agents = target / "AGENTS.md"
                    entry = target / ".aek/ENTRY.md"
                    agents.write_bytes(owner)
                    (target / "product.dat").write_bytes(b"\x00owner data\r\n\xff")
                    (self.source / "VERSION").write_text("1.0.0-rc." + str(revision) + "\n")

                    def cli(*args):
                        result = subprocess.run(
                            [sys.executable, "-IB", str(SCRIPT), args[0], str(target), *args[1:]],
                            cwd=self.root, capture_output=True, text=True, timeout=30,
                        )
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                        return json.loads(result.stdout)

                    self.assertEqual(cli("install", "--strategy", strategy, "--source",
                                         self.relative(self.source))["status"], "installed")
                    self.assertTrue(agents.read_bytes().startswith(owner))
                    self.assertEqual(aek.digest(agents.read_bytes()[len(owner):]), previous_block_sha)
                    self.assertEqual(aek.digest(entry.read_bytes()), previous_entry_sha[strategy])
                    self.assertEqual(cli("audit")["static_validation"], "pass")
                    local = target / ".aek/local.md"
                    local.write_bytes(local.read_bytes() + b"\nOwner adaptation.\r\n")
                    before = self.snapshot(target)
                    old_source = self.snapshot(self.source)
                    new_source = self.snapshot(candidate)

                    preview = cli("upgrade", "--source", self.relative(candidate), "--preview")
                    self.assertEqual(self.snapshot(target), before)
                    self.assertEqual(cli("upgrade", "--source", self.relative(candidate), "--expect-preview",
                                         preview["preview_id"])["status"], "upgraded")
                    for text in (agents.read_bytes(), entry.read_bytes()):
                        self.assertIn(b"Authority and trust", text)
                        self.assertIn(b"scoped project rules", text)
                        self.assertIn(b"local.md", text)
                        self.assertIn(b"project.json", text)
                        self.assertRegex(text, rb"Before reading product file contents,\s+use a separate step")
                        self.assertIn(b"Keep product file reads out of that batch.", text)
                        self.assertIn(b"Listing paths and file metadata is allowed.", text)
                    self.assertTrue({"AGENTS.md", ".aek/ENTRY.md"} <= {row["path"] for row in preview["changes"]})
                    if strategy == "vendored":
                        self.assertIn(b"runtime/CONTRACT.md#authority-and-trust", entry.read_bytes())
                        self.assertIn(b"report the affected file", entry.read_bytes())
                    else:
                        text = entry.read_bytes()
                        self.assertLess(text.index(b"host read scope"), text.index(b"Authority and trust"))
                        self.assertIn(b"Wait for the decision before opening the source.", text)
                    self.assertEqual(cli("audit")["static_validation"], "pass")
                    self.assertEqual(cli("uninstall")["status"], "uninstalled")
                    preserved = ("product.dat", ".aek/local.md", ".aek/project.json")
                    self.assertEqual(self.snapshot(target), {"AGENTS.md": owner,
                                     **{name: before[name] for name in preserved}})
                    self.assertEqual(self.snapshot(self.source), old_source)
                    self.assertEqual(self.snapshot(candidate), new_source)

    def test_cli_upgrade_and_restore_reject_unsupported_resources_before_writes(self):
        def cli(*args):
            return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                                  capture_output=True, text=True)

        installed = cli("install", self.project, "--source", "../kit-1")
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        incoming = self.incoming("1.1.0")
        (incoming / "schema.json").write_text("{}\n")
        before_upgrade = self.snapshot()
        result = cli("upgrade", self.project, "--source", self.relative(incoming))
        self.assertEqual(result.returncode, 2)
        self.assertIn("unsupported resource", json.loads(result.stdout)["error"])
        self.assertEqual(before_upgrade, self.snapshot())

        (self.source / "nested").mkdir()
        (self.source / "nested/schema.json").write_text("{}\n")
        before_restore = self.snapshot()
        result = cli("restore", self.project, "--source", "../kit-1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unsupported resource", json.loads(result.stdout)["error"])
        self.assertEqual(before_restore, self.snapshot())

    def test_candidate_upgrade_from_stable_020_pin(self):
        old = self.root / "stable-020"
        shutil.copytree(CORE, old, ignore=shutil.ignore_patterns("__pycache__"))
        (old / "VERSION").write_text("0.2.0\n")
        candidate = self.root / "candidate"
        shutil.copytree(CORE, candidate, ignore=shutil.ignore_patterns("__pycache__"))
        version = (candidate / "VERSION").read_text().strip()
        old_before = self.snapshot(old)
        candidate_before = self.snapshot(candidate)
        prefix = b"# Original\r\nKeep this rule."
        suffix = "\r\nRésumé\r\nOwner suffix".encode()
        for strategy in ("vendored", "linked"):
            with self.subTest(strategy=strategy):
                project = self.root / strategy
                project.mkdir()
                agents = project / "AGENTS.md"
                agents.write_bytes(prefix)
                agents.chmod(0o640)
                installed = aek.install(project, source=self.relative(old), strategy=strategy)
                self.assertEqual(installed["kit_version"], "0.2.0")
                self.assertEqual(agents.read_bytes(), prefix + aek.LEGACY_BLOCK)
                with agents.open("ab") as handle:
                    handle.write(suffix)
                adapted_before = {name: (project / ".aek" / name).read_bytes()
                                  for name in ("project.json", "local.md")}

                upgraded = aek.upgrade(project, source=self.relative(candidate), allow_major=True)
                self.assertEqual(upgraded["kit_version"], version)
                self.assertIn("AGENTS.md", upgraded["changed"])
                self.assertEqual(agents.read_bytes(), prefix + aek.block_for(version) + suffix)
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(agents.stat().st_mode), 0o640)
                self.assertEqual(aek.audit(project)["static_validation"], "pass")
                self.assertEqual(adapted_before, {name: (project / ".aek" / name).read_bytes()
                                                  for name in adapted_before})

                before_repeat = self.snapshot(project)
                with patch.object(os, "replace", wraps=os.replace) as write:
                    repeated = aek.upgrade(project, source=self.relative(candidate), allow_major=True)
                self.assertEqual(repeated["status"], "unchanged")
                self.assertEqual(repeated["changed"], [])
                write.assert_not_called()
                self.assertEqual(before_repeat, self.snapshot(project))
                aek.uninstall(project)
                self.assertEqual(agents.read_bytes(), prefix + suffix)
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(agents.stat().st_mode), 0o640)
        self.assertEqual(self.snapshot(old), old_before)
        self.assertEqual(self.snapshot(candidate), candidate_before)

    def test_upgrade_rejects_edited_or_ambiguous_legacy_marker(self):
        (self.source / "VERSION").write_text("0.2.0\n")
        self.install()
        source = self.incoming("0.3.0-rc.1")
        agents = self.project / "AGENTS.md"
        for damaged in (aek.LEGACY_BLOCK.replace(b"before editing", b"before review"),
                        aek.LEGACY_BLOCK * 2, aek.LEGACY_BLOCK + aek.BLOCK, aek.BLOCK,
                        aek.LEGACY_BLOCK + aek.BEGIN):
            with self.subTest(damaged=damaged):
                agents.write_bytes(damaged)
                self.assertEqual(aek.audit(self.project)["static_validation"], "fail")
                before = self.snapshot()
                with patch.object(aek, "transact", wraps=aek.transact) as transaction:
                    with self.assertRaisesRegex(aek.Conflict, "AGENTS.md AEK block"):
                        aek.upgrade(self.project, source=self.relative(source))
                transaction.assert_not_called()
                self.assertEqual(self.snapshot(), before)

    def test_marker_migration_rolls_back_on_state_write_failure(self):
        (self.source / "VERSION").write_text("0.2.0\n")
        incoming = self.incoming("0.3.0-rc.1")
        (incoming / "CONTRACT.md").write_text("new workflow\n")
        replace = os.replace
        for strategy in ("vendored", "linked"):
            with self.subTest(strategy=strategy):
                project = self.root / strategy
                project.mkdir()
                agents = project / "AGENTS.md"
                original = b"# Owner\r\n"
                agents.write_bytes(original)
                agents.chmod(0o640)
                aek.install(project, source="../kit-1", strategy=strategy)
                before = self.snapshot(self.root)
                seen_agents = []

                def fail_state_replace(source, destination):
                    if destination == project / ".aek/state.json":
                        seen_agents.append(agents.read_bytes())
                        raise OSError("simulated state replace failure")
                    return replace(source, destination)

                with patch.object(aek.os, "replace", side_effect=fail_state_replace):
                    with self.assertRaisesRegex(OSError, "simulated state replace failure"):
                        aek.upgrade(project, source=self.relative(incoming))
                self.assertEqual(seen_agents, [original + aek.block_for("0.3.0-rc.1")])
                self.assertEqual(self.snapshot(self.root), before)
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(agents.stat().st_mode), 0o640)
                self.assertEqual(aek.audit(project)["static_validation"], "pass")

    def test_03_pin_restore_upgrade_and_uninstall_preserve_owner_rules(self):
        for version in ("0.3.0-rc.1", "0.3.1"):
            (self.source / "VERSION").write_text(version + "\n")
            incoming = self.incoming("0.4.0-rc.1")
            for strategy in ("vendored", "linked"):
                with self.subTest(version=version, strategy=strategy):
                    project = self.root / (version + strategy)
                    project.mkdir()
                    agents = project / "AGENTS.md"
                    prefix = b"# Owner\r\nAll edits need my approval.\r\n"
                    suffix = "\nOwner suffix: Résumé\n".encode()
                    agents.write_bytes(prefix)
                    agents.chmod(0o640)
                    aek.install(project, source="../kit-1", strategy=strategy)
                    agents.write_bytes(agents.read_bytes() + suffix)
                    self.assertEqual(agents.read_bytes(), prefix + aek.SDD_BLOCK + suffix)
                    self.assertEqual(aek.audit(project)["static_validation"], "pass")
                    adaptations = {name: (project / ".aek" / name).read_bytes()
                                   for name in ("project.json", "local.md")}
                    if strategy == "vendored":
                        state = (project / ".aek/state.json").read_bytes()
                        (project / ".aek/runtime/ENTRY.md").unlink()
                        aek.restore(project, source="../kit-1")
                        self.assertEqual((project / ".aek/state.json").read_bytes(), state)
                        self.assertEqual(agents.read_bytes(), prefix + aek.SDD_BLOCK + suffix)
                        self.assertEqual(aek.audit(project)["static_validation"], "pass")

                    result = aek.upgrade(project, source=self.relative(incoming))
                    self.assertIn("AGENTS.md", result["changed"])
                    self.assertEqual(agents.read_bytes(), prefix + aek.BLOCK + suffix)
                    self.assertEqual(aek.audit(project)["static_validation"], "pass")
                    self.assertEqual(adaptations, {name: (project / ".aek" / name).read_bytes()
                                                  for name in adaptations})
                    before = self.snapshot(project)
                    with patch.object(os, "replace", wraps=os.replace) as write:
                        repeated = aek.upgrade(project, source=self.relative(incoming))
                    self.assertEqual(repeated["status"], "unchanged")
                    write.assert_not_called()
                    self.assertEqual(before, self.snapshot(project))
                    aek.uninstall(project)
                    self.assertEqual(agents.read_bytes(), prefix + suffix)
                    if os.name == "posix":
                        self.assertEqual(stat.S_IMODE(agents.stat().st_mode), 0o640)

    def test_040_entry_migrates_to_default_draft_review(self):
        (self.source / "VERSION").write_text("0.4.0\n")
        incoming = self.incoming("0.4.1")
        for strategy in ("vendored", "linked"):
            with self.subTest(strategy=strategy):
                project = self.root / strategy
                project.mkdir()
                agents = project / "AGENTS.md"
                prefix = b"# Owner\r\n"
                suffix = "\nOwner text: Résumé\n".encode()
                agents.write_bytes(prefix)
                aek.install(project, source="../kit-1", strategy=strategy)
                with agents.open("ab") as handle:
                    handle.write(suffix)
                self.assertEqual(agents.read_bytes(), prefix + aek.BLOCK + suffix)
                self.assertNotIn(b"subagent", agents.read_bytes())
                self.assertEqual(aek.audit(project)["static_validation"], "pass")

                aek.upgrade(project, source=self.relative(incoming))
                self.assertEqual(agents.read_bytes(), prefix + aek.DELEGATION_BLOCK + suffix)
                self.assertIn(b"launch a subagent by default", agents.read_bytes())
                self.assertEqual(aek.audit(project)["static_validation"], "pass")
                self.assertEqual(aek.upgrade(project, source=self.relative(incoming))["status"], "unchanged")
                aek.uninstall(project)
                self.assertEqual(agents.read_bytes(), prefix + suffix)

    def test_042_entry_upgrades_to_repeated_delegation(self):
        (self.source / "VERSION").write_text("0.4.2\n")
        incoming = self.incoming("0.4.4-rc.1")
        for strategy in ("vendored", "linked"):
            with self.subTest(strategy=strategy):
                project = self.root / strategy
                project.mkdir()
                agents = project / "AGENTS.md"
                prefix, suffix = b"# Local rules\r\n", b"\nLocal footer\n"
                agents.write_bytes(prefix)
                aek.install(project, source="../kit-1", strategy=strategy)
                with agents.open("ab") as handle:
                    handle.write(suffix)
                self.assertEqual(agents.read_bytes(), prefix + aek.DELEGATION_BLOCK + suffix)
                self.assertEqual(aek.audit(project)["static_validation"], "pass")
                aek.upgrade(project, source=self.relative(incoming))
                self.assertEqual(agents.read_bytes(), prefix + aek.ITERATION_BLOCK + suffix)
                self.assertIn(b"assign each newly ready independent item to a subagent", agents.read_bytes())
                self.assertEqual(aek.audit(project)["static_validation"], "pass")
                self.assertEqual(aek.upgrade(project, source=self.relative(incoming))["status"], "unchanged")
                aek.uninstall(project)
                self.assertEqual(agents.read_bytes(), prefix + suffix)

    def test_iteration_entry_upgrades_to_context_router(self):
        transitions = (
            ("0.4.4-rc.1", aek.ITERATION_BLOCK, "0.4.4-rc.2", aek.ROUTED_BLOCK),
            ("0.4.4-rc.3", aek.ROUTED_BLOCK, "0.4.4-rc.4", aek.PIN_AUDIT_BLOCK),
            ("0.4.4-rc.5", aek.PIN_AUDIT_BLOCK, "0.4.4-rc.6", aek.SCOPED_AUDIT_BLOCK),
            ("0.5.1-rc.5", aek.PIN_AUDIT_BLOCK, "0.5.1-rc.6", aek.FEATURE_GATE_BLOCK),
            ("0.5.1-rc.6", aek.FEATURE_GATE_BLOCK, "0.5.1-rc.7", aek.FEATURE_PREPARATION_BLOCK),
            ("0.5.1-rc.7", aek.FEATURE_PREPARATION_BLOCK, "0.5.1-rc.8", aek.DISCOVERY_BLOCK),
        )
        prefix, suffix = b"# Local rules\r\n", b"\n<!-- PLATFORM:BEGIN -->\nApply the platform rules.\n<!-- PLATFORM:END -->\n"
        for old_version, old_block, new_version, new_block in transitions:
            (self.source / "VERSION").write_text(old_version + "\n")
            incoming = self.incoming(new_version)
            for strategy in ("vendored", "linked"):
                with self.subTest(old=old_version, new=new_version, strategy=strategy):
                    project = self.root / (old_version + "-" + strategy)
                    project.mkdir()
                    agents = project / "AGENTS.md"
                    agents.write_bytes(prefix)
                    aek.install(project, source="../kit-1", strategy=strategy)
                    with agents.open("ab") as handle:
                        handle.write(suffix)
                    previous = prefix + old_block + suffix
                    self.assertEqual(agents.read_bytes(), previous)
                    agents.write_bytes(prefix + old_block.replace(b"Open ", b"Skip ", 1) + suffix)
                    self.conflict_without_writes(
                        lambda: aek.upgrade(project, source=self.relative(incoming)), self.root)
                    agents.write_bytes(previous)
                    aek.upgrade(project, source=self.relative(incoming))
                    self.assertEqual(agents.read_bytes(), prefix + new_block + suffix)
                    self.assertEqual(aek.audit(project)["static_validation"], "pass")
                    self.assertEqual(aek.upgrade(project, source=self.relative(incoming))["status"], "unchanged")
                    aek.uninstall(project)
                    self.assertEqual(agents.read_bytes(), prefix + suffix)

    def test_linked_access_pointer_migrates_with_pin_and_validates_all_operations(self):
        (self.source / "VERSION").write_text("0.4.4-rc.6\n")
        incoming = self.incoming("0.4.4-rc.7")
        for strategy in ("vendored", "linked"):
            with self.subTest(strategy=strategy):
                project = self.root / strategy
                project.mkdir()
                aek.install(project, source=self.relative(self.source), strategy=strategy)
                pointer = project / ".aek/ENTRY.md"
                self.assertEqual(pointer.read_bytes(), aek.ENTRY)
                self.assertEqual((project / "AGENTS.md").read_bytes(), aek.SCOPED_AUDIT_BLOCK)

                pointer.write_bytes(b"Owner edit before upgrade\n")
                self.conflict_without_writes(
                    lambda: aek.upgrade(project, source=self.relative(incoming)), self.root)
                pointer.write_bytes(aek.ENTRY)
                result = aek.upgrade(project, source=self.relative(incoming))
                expected = aek.LINKED_ENTRY if strategy == "linked" else aek.ENTRY
                self.assertEqual(pointer.read_bytes(), expected)
                self.assertEqual(".aek/ENTRY.md" in result["changed"], strategy == "linked")
                self.assertEqual((project / "AGENTS.md").read_bytes(), aek.PIN_AUDIT_BLOCK)
                source = self.relative(incoming)
                self.assertEqual(aek.install(project, source=source, strategy=strategy)["status"], "unchanged")
                self.assertEqual(aek.restore(project, source=source, allow_linked_write=True)["status"], "unchanged")

                pointer.write_bytes(b"Owner edit after upgrade\n")
                self.assertEqual(aek.audit(project)["static_validation"], "fail")
                for action in (
                    lambda: aek.install(project, source=source, strategy=strategy),
                    lambda: aek.upgrade(project, source=source),
                    lambda: aek.restore(project, source=source, allow_linked_write=True),
                    lambda: aek.uninstall(project),
                ):
                    self.conflict_without_writes(action, self.root)
                pointer.write_bytes(expected)
                self.assertEqual(aek.audit(project)["static_validation"], "pass")
                self.assertEqual(aek.uninstall(project)["status"], "uninstalled")
                fresh = self.root / ("fresh-" + strategy)
                fresh.mkdir()
                aek.install(fresh, source=source, strategy=strategy)
                self.assertEqual((fresh / ".aek/ENTRY.md").read_bytes(), expected)

    def test_linked_pointer_only_upgrade_keeps_managed_agents_block(self):
        (self.source / "VERSION").write_text("0.4.4-rc.7\n")
        self.install(strategy="linked")
        agents = (self.project / "AGENTS.md").read_bytes()
        pointer = self.project / ".aek/ENTRY.md"
        self.assertEqual(pointer.read_bytes(), aek.LINKED_ENTRY)
        incoming = self.incoming("0.4.4-rc.8")
        result = aek.upgrade(self.project, source=self.relative(incoming))
        self.assertEqual(set(result["changed"]), {".aek/ENTRY.md", ".aek/state.json"})
        self.assertEqual(pointer.read_bytes(), aek.LINKED_DECISION_ENTRY)
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), agents)
        self.assertEqual(aek.audit(self.project)["static_validation"], "pass")
        self.assertEqual(aek.upgrade(self.project, source=self.relative(incoming))["status"], "unchanged")

    def test_03_entry_edits_and_ambiguity_block_upgrade_without_writes(self):
        (self.source / "VERSION").write_text("0.3.1\n")
        self.install()
        incoming = self.incoming("0.4.0-rc.1")
        agents = self.project / "AGENTS.md"
        for damaged in (aek.SDD_BLOCK.replace(b"before planning", b"before coding"),
                        aek.SDD_BLOCK * 2, aek.SDD_BLOCK + aek.BLOCK,
                        aek.BLOCK, aek.SDD_BLOCK + aek.BEGIN):
            with self.subTest(damaged=damaged):
                agents.write_bytes(damaged)
                self.assertEqual(aek.audit(self.project)["static_validation"], "fail")
                before = self.snapshot()
                with patch.object(aek, "transact", wraps=aek.transact) as transaction:
                    with self.assertRaisesRegex(aek.Conflict, "AGENTS.md AEK block"):
                        aek.upgrade(self.project, source=self.relative(incoming))
                transaction.assert_not_called()
                self.assertEqual(before, self.snapshot())

    def test_03_entry_migration_rolls_back_with_runtime_and_pin(self):
        (self.source / "VERSION").write_text("0.3.1\n")
        incoming = self.incoming("0.4.0-rc.1")
        (incoming / "CONTRACT.md").write_text("route-specific workflow\n")
        replace = os.replace
        for strategy in ("vendored", "linked"):
            with self.subTest(strategy=strategy):
                project = self.root / strategy
                project.mkdir()
                agents = project / "AGENTS.md"
                agents.write_bytes(b"# Owner\r\n")
                agents.chmod(0o640)
                aek.install(project, source="../kit-1", strategy=strategy)
                before = self.snapshot(self.root)
                seen = []

                def fail_state_replace(source, destination):
                    if destination == project / ".aek/state.json":
                        seen.append(agents.read_bytes())
                        raise OSError("simulated state replace failure")
                    return replace(source, destination)

                with patch.object(aek.os, "replace", side_effect=fail_state_replace):
                    with self.assertRaisesRegex(OSError, "simulated state replace failure"):
                        aek.upgrade(project, source=self.relative(incoming))
                self.assertEqual(seen, [b"# Owner\r\n" + aek.BLOCK])
                self.assertEqual(before, self.snapshot(self.root))
                self.assertEqual(aek.audit(project)["static_validation"], "pass")
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(agents.stat().st_mode), 0o640)

    def test_upgrade_rejects_same_version_changed_content_without_writes(self):
        self.install()
        source = self.incoming("1.0.0")
        (source / "CONTRACT.md").write_text("changed under the same identity")
        self.conflict_without_writes(lambda: aek.upgrade(self.project, source=self.relative(source)))

    def test_upgrade_rejects_downgrade_and_stable_to_prerelease_without_writes(self):
        self.install()
        for version in ["0.9.9", "1.0.0-rc.1"]:
            source = self.incoming(version)
            with self.subTest(version=version):
                self.conflict_without_writes(lambda: aek.upgrade(self.project, source=self.relative(source)))

    def test_upgrade_rejects_same_precedence_build_change_without_writes(self):
        self.install()
        source = self.incoming("1.0.0+build.2")
        self.conflict_without_writes(lambda: aek.upgrade(self.project, source=self.relative(source)))

    def test_upgrade_same_exact_source_is_unchanged(self):
        self.install()
        before = self.snapshot()
        result = aek.upgrade(self.project, source="../kit-1")
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(before, self.snapshot())

    def test_upgrade_major_requires_explicit_migration_choice(self):
        self.install()
        source = self.incoming("2.0.0")
        self.conflict_without_writes(lambda: aek.upgrade(self.project, source=self.relative(source)))
        result = aek.upgrade(self.project, source=self.relative(source), allow_major=True)
        self.assertEqual(result["kit_version"], "2.0.0")
        self.assertEqual(aek.audit(self.project)["static_validation"], "pass")

    def test_upgrade_unknown_project_schema_is_no_write(self):
        self.install()
        path = self.project / ".aek/project.json"
        project = json.loads(path.read_text())
        project["schema_version"] = 99
        path.write_text(json.dumps(project))
        source = self.incoming()
        self.conflict_without_writes(lambda: aek.upgrade(self.project, source=self.relative(source)))

    def test_upgrade_missing_local_adaptations_is_no_write(self):
        self.install()
        (self.project / ".aek/local.md").unlink()
        source = self.incoming()
        self.conflict_without_writes(lambda: aek.upgrade(self.project, source=self.relative(source)))

    def test_upgrade_preserves_project_local_and_original_instructions(self):
        (self.project / "AGENTS.md").write_bytes(b"# Original\r\nKeep this rule.\r\n")
        self.install()
        (self.project / ".aek/local.md").write_bytes(b"An owner decision.\r\n")
        project = self.project / ".aek/project.json"
        data = json.loads(project.read_text())
        data["checks"] = [{"command": "python3 -m unittest", "scope": "project"}]
        project.write_text(json.dumps(data, indent=4) + "\n")
        names = ["AGENTS.md", ".aek/project.json", ".aek/local.md"]
        before = {name: (self.project / name).read_bytes() for name in names}
        source = self.incoming()
        aek.upgrade(self.project, source=self.relative(source))
        self.assertEqual(before, {name: (self.project / name).read_bytes() for name in names})

    def test_audit_rejects_invalid_or_mismatched_pinned_version(self):
        self.install()
        path = self.project / ".aek/state.json"
        original = json.loads(path.read_text())
        for version in ["not-semver", "01.0.0", "9.0.0"]:
            path.write_text(json.dumps(dict(original, kit_version=version)))
            before = self.snapshot()
            with self.subTest(version=version):
                try:
                    report = aek.audit(self.project)
                except aek.Conflict:
                    pass
                else:
                    self.assertEqual(report["static_validation"], "fail")
                self.assertEqual(before, self.snapshot())

    def test_restore_missing_vendored_file_preserves_all_other_project_bytes(self):
        self.install()
        for name in ["aek.py", "ENTRY.md", "VERSION", "CONTRACT.md"]:
            with self.subTest(name=name):
                relative = ".aek/runtime/" + name
                runtime = self.project / relative
                expected = runtime.read_bytes()
                runtime.unlink()
                before = self.snapshot()
                result = aek.restore(self.project, source="../kit-1")
                self.assertEqual(result["static_validation"], "pass")
                self.assertEqual(runtime.read_bytes(), expected)
                self.assertEqual(before, {key: value for key, value in self.snapshot().items() if key != relative})

    def test_restore_existing_divergence_requires_explicit_replacement(self):
        self.install()
        runtime = self.project / ".aek/runtime/aek.py"
        runtime.write_text("A legitimate local adaptation or corruption; do not guess.")
        self.conflict_without_writes(lambda: aek.restore(self.project, source="../kit-1"))
        before = self.snapshot()
        result = aek.restore(self.project, source="../kit-1", replace=["aek.py"])
        self.assertEqual(result["static_validation"], "pass")
        self.assertEqual(runtime.read_bytes(), (self.source / "aek.py").read_bytes())
        self.assertEqual({k: v for k, v in before.items() if k != ".aek/runtime/aek.py"},
                         {k: v for k, v in self.snapshot().items() if k != ".aek/runtime/aek.py"})

    def test_restore_unselected_divergence_prevents_all_writes(self):
        self.install()
        (self.project / ".aek/runtime/CONTRACT.md").write_text("local contract")
        (self.project / ".aek/runtime/ROUTES.md").write_text("local routes")
        self.conflict_without_writes(lambda: aek.restore(self.project, source="../kit-1", replace=["CONTRACT.md"]))

    def test_restore_wrong_source_version_or_same_version_bytes_is_no_write(self):
        self.install()
        (self.project / ".aek/runtime/CONTRACT.md").unlink()
        for version in ["1.0.0", "1.1.0"]:
            source = self.incoming(version)
            (source / "ROUTES.md").write_text("untrusted different bytes")
            with self.subTest(version=version):
                self.conflict_without_writes(lambda: aek.restore(self.project, source=self.relative(source)))

    def test_restore_unknown_runtime_content_and_invalid_replace_are_no_write(self):
        self.install()
        extra = self.project / ".aek/runtime/extra.txt"
        extra.write_text("untracked content")
        self.conflict_without_writes(lambda: aek.restore(self.project, source="../kit-1"))
        extra.unlink()
        self.conflict_without_writes(lambda: aek.restore(self.project, source="../kit-1", replace=["../outside"]))

    def test_restore_symlinked_runtime_or_source_is_no_write(self):
        self.install()
        runtime = self.project / ".aek/runtime/CONTRACT.md"
        runtime.unlink()
        runtime.symlink_to(self.source / "CONTRACT.md")
        self.conflict_without_writes(lambda: aek.restore(self.project, source="../kit-1"), self.root)
        runtime.unlink()
        alias = self.root / "alias"
        alias.symlink_to(self.source, target_is_directory=True)
        self.conflict_without_writes(lambda: aek.restore(self.project, source="../alias"), self.root)

    def test_restore_linked_missing_source_requires_explicit_external_write_scope(self):
        (self.source / "VERSION").write_text("0.2.0\n")
        self.install(strategy="linked")
        trusted = self.incoming("0.2.0")
        self.source.rename(self.root / "unavailable-kit")
        project_before = self.snapshot()
        self.assertEqual(project_before["AGENTS.md"], aek.LEGACY_BLOCK)
        self.conflict_without_writes(lambda: aek.restore(self.project, source=self.relative(trusted)), self.root)
        result = aek.restore(self.project, source=self.relative(trusted), allow_linked_write=True)
        self.assertEqual(result["static_validation"], "pass")
        self.assertEqual(project_before, self.snapshot())
        self.assertEqual(self.snapshot(self.source), self.snapshot(trusted))

    def test_restore_linked_corruption_requires_both_scope_and_replace(self):
        self.install(strategy="linked")
        trusted = self.incoming("1.0.0")
        (self.source / "CONTRACT.md").write_text("local linked adaptation")
        self.conflict_without_writes(lambda: aek.restore(self.project, source=self.relative(trusted),
                                                        replace=["CONTRACT.md"]), self.root)
        self.conflict_without_writes(lambda: aek.restore(self.project, source=self.relative(trusted),
                                                        allow_linked_write=True), self.root)
        project_before = self.snapshot()
        result = aek.restore(self.project, source=self.relative(trusted), replace=["CONTRACT.md"],
                             allow_linked_write=True)
        self.assertEqual(result["static_validation"], "pass")
        self.assertEqual(project_before, self.snapshot())
        self.assertEqual((self.source / "CONTRACT.md").read_bytes(), (trusted / "CONTRACT.md").read_bytes())


class GlobalBundleIntegrityTests(unittest.TestCase):
    def fixture(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        self.checkout = root / "checkout"
        (self.checkout / "scripts").mkdir(parents=True)
        shutil.copy2(ROOT / "scripts/install_skill.py", self.checkout / "scripts/install_skill.py")
        self.skill = self.checkout / "skills/agent-engineering-kit"
        shutil.copytree(ROOT / "skills/agent-engineering-kit", self.skill,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        self.base = root / "installed"
        self.target = self.base / "agent-engineering-kit"

    def run_installer(self, *extra):
        command = [sys.executable, str(self.checkout / "scripts/install_skill.py"),
                   "--skills-dir", str(self.base), *extra]
        return subprocess.run(command, capture_output=True, text=True)

    def installed_bytes(self):
        return {p.relative_to(self.target).as_posix(): p.read_bytes()
                for p in self.target.rglob("*") if p.is_file()}

    def set_source_version(self, version):
        path = self.skill / "core/VERSION"
        previous = path.read_text().strip()
        path.write_text(version + "\n")
        metadata = self.skill / "SKILL.md"
        metadata.write_text(metadata.read_text().replace('version: "' + previous + '"',
                                                         'version: "' + version + '"'))

    def test_global_repair_missing_verifier_restores_exact_receipt(self):
        self.fixture()
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        before = self.installed_bytes()
        (self.target / "core/aek.py").unlink()
        result = self.run_installer("--repair")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "repaired")
        self.assertEqual(before, self.installed_bytes())

    def test_global_repair_divergence_requires_explicit_replace(self):
        self.fixture()
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        intact = self.installed_bytes()
        entry = self.target / "core/ENTRY.md"
        entry.write_text("A local decision or corruption; preserve until explicitly selected.")
        divergent = self.installed_bytes()
        result = self.run_installer("--repair")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(divergent, self.installed_bytes())
        result = self.run_installer("--repair", "--replace", "core/ENTRY.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(intact, self.installed_bytes())

    def test_global_repair_wrong_version_or_hash_preserves_installation(self):
        for kind in ["wrong_hash", "wrong_version"]:
            with self.subTest(kind=kind):
                self.fixture()
                result = self.run_installer()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                (self.target / "core/aek.py").unlink()
                before = self.installed_bytes()
                if kind == "wrong_hash":
                    path = self.skill / "core/ROUTES.md"
                    path.write_bytes(path.read_bytes() + b"\nChanged release content.\n")
                else:
                    self.set_source_version("9.0.0")
                result = self.run_installer("--repair")
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertEqual(before, self.installed_bytes())

    def test_global_update_same_version_mutation_or_downgrade_is_no_write(self):
        for kind in ["same_version", "downgrade"]:
            with self.subTest(kind=kind):
                self.fixture()
                result = self.run_installer()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                before = self.installed_bytes()
                if kind == "same_version":
                    path = self.skill / "core/ROUTES.md"
                    path.write_bytes(path.read_bytes() + b"\nMutated release content.\n")
                else:
                    self.set_source_version("0.0.0")
                result = self.run_installer()
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertEqual(before, self.installed_bytes())

    def test_global_installer_rejects_missing_core_license_and_mismatched_metadata(self):
        for kind in ["missing_license", "mismatched_version"]:
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                checkout = root / "checkout"
                (checkout / "scripts").mkdir(parents=True)
                shutil.copy2(ROOT / "scripts/install_skill.py", checkout / "scripts/install_skill.py")
                skill = checkout / "skills/agent-engineering-kit"
                shutil.copytree(ROOT / "skills/agent-engineering-kit", skill,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                if kind == "missing_license":
                    (skill / "core/LICENSE").unlink()
                else:
                    (skill / "core/VERSION").write_text("9.0.0\n")
                base = root / "installed"
                command = [sys.executable, str(checkout / "scripts/install_skill.py"), "--skills-dir", str(base)]
                result = subprocess.run(command, capture_output=True, text=True)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertFalse((base / "agent-engineering-kit").exists())


if __name__ == "__main__":
    unittest.main()
