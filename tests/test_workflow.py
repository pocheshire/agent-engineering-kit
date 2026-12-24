"""Portable workflow semantics; synthetic fixtures never invoke a host/model."""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

CORE = Path(__file__).resolve().parents[1] / "skills/agent-engineering-kit/core"
spec = importlib.util.spec_from_file_location("aek_workflow", CORE / "workflow.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)


class WorkflowTests(unittest.TestCase):
    def task(self):
        task = w.template("task")
        task["budgets"]["attempts"] = 8
        return task

    def attempt(self, task, history=None, passed=False):
        history = history or []
        a = w.template("attempt")
        a.update(id="attempt-%d" % (len(history) + 1), task_digest=w.task_digest(task),
                 task_id=task["id"], sequence=len(history) + 1,
                 previous_attempt_digest=w.digest(history[-1]) if history else None,
                 usage={"tokens": 10, "seconds": 2, "tool_calls": 1, "cost": .01})
        if passed:
            a["checks"][0].update(status="pass", executed=1, evidence=["synthetic-raw-result"])
            a["remaining_delta"] = []
            a["review"] = {"reviewer": "independent-test-reviewer", "independent": True,
                           "revision": a["revision"], "result": "pass", "evidence": ["synthetic-review"]}
        return a

    def make_run(self, index, passed=True):
        r = w.template("run")
        r.update(id="run-%d" % index, invocation_id="invocation-%d" % index,
                 trace_hash=w.digest(index), live=True, observed=copy.deepcopy(r["requested"]),
                 source_hash=w.digest("synthetic run source"), fixtures_hash=w.digest("synthetic run fixtures"),
                 artifacts={"synthetic-trace": w.digest(index)},
                 usage={"tokens": 10, "seconds": 2, "tool_calls": 1, "cost": .1})
        r["cases"][0].update(status="pass" if passed else "fail", executed=1, evidence=["synthetic-result"])
        return r

    def cli(self, args, stdin=""):
        stream = io.StringIO()
        with patch.object(sys, "stdin", io.StringIO(stdin)), contextlib.redirect_stdout(stream):
            code = w.main(args)
        return code, json.loads(stream.getvalue())

    def approval_files(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        spec_path = root / "spec.md"
        spec_path.write_bytes(b"# v1\nUse tabs.\n")
        plan_path = root / "plan.md"
        plan_path.write_bytes(b"# v1\nImplement the accepted output and verify it.\n")
        return root, spec_path, plan_path

    def gate(self, stage, spec_path, *, plan=None, approved_spec=None, approved_plan=None):
        args = ["gate", stage, "--spec", str(spec_path)]
        for option, value in (("--plan", plan), ("--approved-spec", approved_spec), ("--approved-plan", approved_plan)):
            if value is not None:
                args.extend((option, str(value)))
        return self.cli(args)

    def test_gate_requires_each_approval_and_is_read_only(self):
        root, spec_path, plan_path = self.approval_files()
        before = {path.name: path.read_bytes() for path in root.iterdir()}
        code, result = self.gate("plan", spec_path)
        self.assertEqual((code, result["status"]), (1, "awaiting_spec_approval"))
        spec_id = result["spec_id"]
        self.assertEqual(spec_id, hashlib.sha256(spec_path.read_bytes()).hexdigest())
        code, result = self.gate("plan", spec_path, approved_spec=spec_id)
        self.assertEqual((code, result["status"]), (0, "ready_to_plan"))
        code, result = self.gate("implement", spec_path, approved_spec=spec_id)
        self.assertEqual((code, result["status"]), (1, "awaiting_plan"))
        code, result = self.gate("implement", spec_path, plan=plan_path)
        self.assertEqual((code, result["status"]), (1, "awaiting_spec_approval"))
        self.assertIsNone(result.get("plan_id"))
        code, result = self.gate("implement", spec_path, plan=plan_path, approved_spec=spec_id)
        self.assertEqual((code, result["status"]), (1, "awaiting_plan_approval"))
        plan_id = result["plan_id"]
        self.assertRegex(plan_id, r"^[0-9a-f]{64}$")
        self.assertNotEqual(spec_id, plan_id)
        code, result = self.gate("implement", spec_path, plan=plan_path, approved_spec=spec_id, approved_plan=plan_id)
        self.assertEqual((code, result["status"]), (0, "ready_to_implement"))
        self.assertEqual((result["spec_id"], result["plan_id"]), (spec_id, plan_id))
        self.assertEqual({path.name: path.read_bytes() for path in root.iterdir()}, before)

    def test_gate_rejects_stale_swapped_and_other_spec_approvals(self):
        root, spec_path, plan_path = self.approval_files()
        code, spec_result = self.gate("plan", spec_path)
        self.assertEqual((code, spec_result["status"]), (1, "awaiting_spec_approval"))
        spec_id = spec_result["spec_id"]
        _, plan_result = self.gate("implement", spec_path, plan=plan_path, approved_spec=spec_id)
        plan_id = plan_result["plan_id"]
        for supplied_spec, supplied_plan, status in (
            (plan_id, spec_id, "awaiting_spec_approval"),
            (None, plan_id, "awaiting_spec_approval"),
            (spec_id, spec_id, "awaiting_plan_approval"),
        ):
            with self.subTest(approved_spec=supplied_spec, approved_plan=supplied_plan):
                code, result = self.gate("implement", spec_path, plan=plan_path,
                                         approved_spec=supplied_spec, approved_plan=supplied_plan)
                self.assertEqual((code, result["status"]), (1, status))

        progress = root / "tasks.md"
        progress.write_bytes(b"- [x] Verified actual output\n")
        code, result = self.gate("implement", spec_path, plan=plan_path, approved_spec=spec_id, approved_plan=plan_id)
        self.assertEqual((code, result["status"]), (0, "ready_to_implement"))
        self.assertEqual((result["spec_id"], result["plan_id"]), (spec_id, plan_id))

        original_plan = plan_path.read_bytes()
        for edit in (b'\n- [x] Done\n', b'\nStatus: approved\n', b' '):
            with self.subTest(plan_edit=edit):
                plan_path.write_bytes(original_plan + edit)
                code, result = self.gate("implement", spec_path, plan=plan_path,
                                         approved_spec=spec_id, approved_plan=plan_id)
                self.assertEqual((code, result["status"]), (1, "awaiting_plan_approval"))
        plan_path.write_bytes(original_plan)

        plan_path.write_bytes(b"# v1\nImplement output, defer tests.\n")
        code, result = self.gate("implement", spec_path, plan=plan_path, approved_spec=spec_id, approved_plan=plan_id)
        self.assertEqual((code, result["status"]), (1, "awaiting_plan_approval"))
        self.assertNotEqual(plan_id, result["plan_id"])
        plan_path.write_bytes(b"# v1\nImplement the accepted output and verify it.\n")

        spec_path.write_bytes(b"# v1\nUse pipes.\n")
        code, result = self.gate("implement", spec_path, plan=plan_path, approved_spec=spec_id, approved_plan=plan_id)
        self.assertEqual((code, result["status"]), (1, "awaiting_spec_approval"))
        other_spec_id = result["spec_id"]
        self.assertNotEqual(spec_id, other_spec_id)
        code, result = self.gate("implement", spec_path, plan=plan_path, approved_spec=other_spec_id, approved_plan=plan_id)
        self.assertEqual((code, result["status"]), (1, "awaiting_plan_approval"))
        self.assertNotEqual(plan_id, result["plan_id"])

    def test_gate_rejects_invalid_input(self):
        root, spec_path, plan_path = self.approval_files()
        spec_id = hashlib.sha256(spec_path.read_bytes()).hexdigest()
        code, result = self.gate("plan", spec_path, approved_spec=spec_id)
        self.assertEqual((code, result["status"]), (0, "ready_to_plan"))
        for args in (
            ("gate", "plan"),
            ("gate", "plan", "--spec", str(root / "missing.md")),
            ("gate", "plan", "--spec", str(root)),
            ("gate", "plan", "--spec", str(spec_path), "--approved-spec", "bad"),
            ("gate", "implement", "--spec", str(spec_path), "--approved-spec", spec_id,
             "--plan", str(plan_path), "--approved-plan", "bad"),
            ("gate", "implement", "--spec", str(spec_path), "--approved-spec", spec_id,
             "--plan", str(root / "missing-plan.md")),
        ):
            with self.subTest(args=args):
                code, result = self.cli(list(args))
                self.assertEqual((code, result["status"]), (2, "error"))

    def test_templates_are_valid_but_not_observations(self):
        for kind in w.KINDS:
            self.assertEqual(w.validate(w.template(kind))["kind"], kind)
        self.assertFalse(w.assessment(w.template("modernization"))["ready"])
        self.assertFalse(w.assessment(w.template("delegation"))["ready"])
        with self.assertRaises(w.Invalid):
            w.stability(["case-1"], 1, [w.template("run")])

    def test_strict_types_nonfinite_and_duplicate_ids(self):
        for value in (True, 0, -1, float("inf"), float("nan")):
            task = self.task()
            task["budgets"]["attempts"] = value
            with self.assertRaises(w.Invalid):
                w.validate(task)
        for mutation in (lambda t: t.update(version=True),
                         lambda t: t["checks"].append(copy.deepcopy(t["checks"][0])),
                         lambda t: t["checks"][0].pop("id"),
                         lambda t: t.update(checks=[])):
            task = self.task()
            mutation(task)
            with self.assertRaises(w.Invalid):
                w.validate(task)

    def test_complete_requires_actual_current_checks_and_review(self):
        t = self.task()
        a = self.attempt(t, passed=True)
        self.assertEqual(w.next_action(t, [a])["action"], "complete")
        for mutate, expected in ((lambda x: x.update(review=None), "stop"),
                                 (lambda x: x["review"].update(reviewer=x["author"]), "stop"),
                                 (lambda x: x["review"].update(reviewer=f' {x["author"]} '), "stop"),
                                 (lambda x: x["review"].update(revision="old"), "stop"),
                                 (lambda x: x["checks"][0].update(revision="old"), "continue"),
                                 (lambda x: x["checks"][0].update(evidence=["unknown", " <pending>"]), "continue"),
                                 (lambda x: x["checks"][0].update(status="skip"), "continue"),
                                 (lambda x: x.update(checks=[]), "continue")):
            b = copy.deepcopy(a)
            mutate(b)
            with self.subTest(attempt=b):
                self.assertEqual(w.validate(b), b)
                self.assertEqual(w.next_action(t, [b])["action"], expected)
        for required in (True, False):
            t["independent_review_required"] = required
            b = self.attempt(t, passed=True)
            b["revision"] = b["checks"][0]["revision"] = b["review"]["revision"] = " TBD "
            with self.subTest(review_required=required):
                self.assertEqual(w.validate(b), b)
                self.assertEqual(w.next_action(t, [b])["action"], "continue")
        t["independent_review_required"] = True
        a["checks"][0]["executed"] = 0
        with self.assertRaises(w.Invalid):
            w.next_action(t, [a])

    def test_open_review_requests_stop_until_each_is_explicitly_resolved(self):
        task = self.task()
        task["independent_review_required"] = False
        first = self.attempt(task, passed=True)
        first["review"]["result"] = "changes_requested"
        second = self.attempt(task, [first], passed=True)
        second["review"]["result"] = "changes_requested"
        history = [first, second]
        current = self.attempt(task, history, passed=True)
        current["revision"] = "repaired-revision"
        current["checks"][0]["revision"] = current["revision"]
        current["review"]["revision"] = current["revision"]
        resolutions = [{"attempt_id": attempt["id"], "revision": current["revision"],
                        "decided_by": attempt["review"]["reviewer"],
                        "decision": "resolved",
                        "evidence": ["synthetic-repair-result"]} for attempt in history]

        with tempfile.TemporaryDirectory() as directory:
            history_path = Path(directory) / "history.json"

            def assess(attempts):
                history_path.write_text(json.dumps(attempts), encoding="utf-8")
                code, result = self.cli(["next", "--task", "-", "--history", str(history_path)], json.dumps(task))
                self.assertEqual(code, 0)
                return result

            result = assess([first])
            self.assertEqual(result["action"], "stop")
            self.assertEqual(result["reasons"], ["open_review_changes_requested"])
            self.assertEqual(result["open_review_attempt_ids"], [first["id"]])
            for receipt in (None, current["review"]):
                observed = dict(current, review=receipt)
                result = assess([*history, observed])
                self.assertEqual(result["action"], "stop")
                self.assertEqual(result["open_review_attempt_ids"], [first["id"], second["id"]])
            current["review_resolutions"] = resolutions[:1]
            result = assess([*history, current])
            self.assertEqual(result["action"], "stop")
            self.assertEqual(result["open_review_attempt_ids"], [second["id"]])
            current["review_resolutions"] = resolutions
            current["review"] = None  # The task requires no independent review.
            result = assess([*history, current])
            self.assertEqual(result["action"], "complete")
            self.assertEqual(result["open_review_attempt_ids"], [])
            current_only = self.attempt(task, passed=True)
            self.assertEqual(assess([current_only])["action"], "complete")
            current_only["review"] = None
            self.assertEqual(assess([current_only])["action"], "complete")

    def test_review_resolution_reference_and_independent_review_are_checked(self):
        task = self.task()
        first = self.attempt(task, passed=True)
        first["review"]["result"] = "changes_requested"
        second = self.attempt(task, [first], passed=True)
        resolution = {"attempt_id": first["id"], "revision": second["revision"],
                      "decided_by": "designated-owner", "decision": "resolved",
                      "evidence": ["synthetic-decision"]}
        for attempt_id in ("absent-attempt", second["id"]):
            with self.subTest(reference=attempt_id), self.assertRaisesRegex(w.Invalid, attempt_id):
                w.next_action(task, [first, dict(second, review_resolutions=[dict(resolution, attempt_id=attempt_id)])])
        for field in ("revision", "decided_by", "decision", "evidence"):
            malformed = dict(resolution)
            del malformed[field]
            with self.subTest(field=field), self.assertRaisesRegex(w.Invalid, field):
                w.next_action(task, [first, dict(second, review_resolutions=[malformed])])
        for field, value in (("revision", "unrelated-code"), ("decision", "changes_requested")):
            invalid = dict(resolution, **{field: value})
            with self.subTest(field=field), self.assertRaisesRegex(w.Invalid, field):
                w.next_action(task, [first, dict(second, review_resolutions=[invalid])])
        second["review_resolutions"] = [resolution]
        stale = dict(second, review=dict(second["review"], revision="previous-code"))
        self.assertEqual(w.next_action(task, [first, stale])["reasons"],
                         ["missing_independent_review_for_current_revision"])
        self.assertEqual(w.next_action(task, [first, second])["action"], "complete")

    def test_budget_stop_reports_open_review_requests(self):
        task = self.task()
        task["budgets"]["attempts"] = 1
        first = self.attempt(task, passed=True)
        first["review"]["result"] = "changes_requested"
        result = w.next_action(task, [first])
        self.assertEqual(result["action"], "stop")
        self.assertEqual(result["reasons"], ["budget_exhausted", "open_review_changes_requested"])
        self.assertEqual(result["open_review_attempt_ids"], [first["id"]])

    def test_review_placeholders_do_not_count_as_evidence(self):
        task = self.task()
        first = self.attempt(task, passed=True)
        for attempt in (dict(first, author="Unknown "),
                        dict(first, review=dict(first["review"], reviewer="unknown")),
                        dict(first, review=dict(first["review"], evidence=["TBD"])),
                        dict(first, review=dict(first["review"], evidence=[" <pending>"]))):
            with self.subTest(review=attempt["review"], author=attempt["author"]):
                self.assertEqual(w.validate(attempt), attempt)
                result = w.next_action(task, [attempt])
                self.assertEqual(result["action"], "stop")
                self.assertEqual(result["reasons"], ["missing_independent_review_for_current_revision"])

        task["independent_review_required"] = False
        first = self.attempt(task, passed=True)
        first["review"]["result"] = "changes_requested"
        second = self.attempt(task, [first], passed=True)
        closure = {"attempt_id": first["id"], "revision": second["revision"],
                   "decided_by": "designated-owner", "decision": "resolved",
                   "evidence": ["synthetic-decision"]}
        for fields in ({"decided_by": "unknown"}, {"evidence": ["unknown", "<result reference>"]}):
            attempt = dict(second, review_resolutions=[dict(closure, **fields)])
            with self.subTest(closure=fields), self.assertRaisesRegex(w.Invalid, "review_resolutions"):
                w.next_action(task, [first, attempt])
        attempt = dict(second, revision=" <current-revision>",
                       review_resolutions=[dict(closure, revision=" <current-revision>")])
        with self.assertRaisesRegex(w.Invalid, "review_resolutions.revision"):
            w.next_action(task, [first, attempt])

    def test_material_findings_persist_across_retries(self):
        t = self.task()
        a = self.attempt(t)
        a["findings"] = [{"id": "bug", "severity": "high", "status": "open", "evidence": ["synthetic-result"]}]
        b = self.attempt(t, [a], passed=True)
        self.assertEqual(w.next_action(t, [a, b])["action"], "continue")
        b["findings"] = [dict(a["findings"][0], severity="low")]
        self.assertEqual(w.next_action(t, [a, b])["action"], "continue")
        b["findings"] = [dict(a["findings"][0], status="resolved", severity="low", evidence=[" <pending>"])]
        self.assertEqual(w.validate(b), b)
        self.assertEqual(w.next_action(t, [a, b])["action"], "continue")
        b["findings"] = [dict(a["findings"][0], status="resolved", evidence=["unknown", "synthetic-result"])]
        self.assertEqual(w.next_action(t, [a, b])["action"], "complete")
        c = self.attempt(t, [a, b], passed=True)
        c["findings"] = [dict(b["findings"][0], evidence=["unknown"])]
        self.assertEqual(w.next_action(t, [a, b, c])["action"], "complete")

    def test_history_binding_order_and_contract_changes(self):
        t = self.task()
        a = self.attempt(t)
        b = self.attempt(t, [a])
        current = self.attempt(t, [a], passed=True)
        current['revision'] = 'updated-code'
        current['checks'][0]['revision'] = 'updated-code'
        current['review']['revision'] = 'updated-code'
        self.assertEqual(w.next_action(t, [a, current])['action'], 'complete')
        for history in ([b, a], [a, a], [b]):
            with self.assertRaises(w.Invalid):
                w.next_action(t, history)
        b["previous_attempt_digest"] = "f" * 64
        with self.assertRaises(w.Invalid):
            w.next_action(t, [a, b])
        t["outcome"] += " changed"
        with self.assertRaises(w.Invalid):
            w.next_action(t, [a])
        t = self.task()
        t['metadata'] = 'A new field also changes the task object'
        with self.assertRaises(w.Invalid):
            w.next_action(t, [a])

    def test_cumulative_budgets_include_failed_attempts(self):
        t = self.task()
        t["budgets"]["tokens"] = 20
        a = self.attempt(t)
        b = self.attempt(t, [a], passed=True)
        result = w.next_action(t, [a, b])
        self.assertEqual(result["usage"]["tokens"], 20)
        self.assertEqual(result["reasons"], ["budget_exhausted"])
        a["usage"]["tokens"] = None
        b = self.attempt(t, [a], passed=True)
        self.assertEqual(w.next_action(t, [a, b])["reasons"], ["unknown_token_usage_under_explicit_cap"])
        t = self.task()
        t["budgets"]["attempts"] = 1
        self.assertEqual(w.next_action(t, [self.attempt(t, passed=True)])["reasons"], ["budget_exhausted"])
        for metric, action, reasons in (
            ('seconds', 'stop', ['unknown_time_usage']),
            ('tokens', 'complete', ['mandatory_checks_verified']),
            ('cost', 'complete', ['mandatory_checks_verified']),
        ):
            with self.subTest(unknown=metric):
                t = self.task()
                a = self.attempt(t, passed=True)
                a['usage'][metric] = None
                result = w.next_action(t, [a])
                self.assertEqual((result['action'], result['reasons']), (action, reasons))
                self.assertIsNone(result['usage'][metric])

    def test_authority_native_goals_and_no_progress(self):
        t = self.task()
        t["nativeGoals"] = {"requested": True}
        self.assertFalse(w.next_action(t, [])["native_goals_activated"])
        t["authority"]["requires_publication"] = True
        self.assertEqual(w.next_action(t, [])["reasons"], ["missing_authority"])
        t = self.task()
        a = self.attempt(t)
        a["failure_fingerprints"] = ["same-failure"]
        b = self.attempt(t, [a])
        b["failure_fingerprints"] = ["same-failure"]
        self.assertEqual(w.next_action(t, [a, b])["reasons"], ["unchanged_failure_fingerprints_without_progress"])
        a["remaining_delta"].append("another-delta")
        b["previous_attempt_digest"] = w.digest(a)
        self.assertEqual(w.next_action(t, [a, b])["action"], "continue")

    def test_stability_statistics_and_unknown_totals(self):
        runs = [self.make_run(1), self.make_run(2, False), self.make_run(3)]
        result = w.stability(["case-1"], 3, runs)
        self.assertEqual(result["status"], "unstable")
        self.assertEqual(result["cases"]["case-1"]["flips"], 2)
        self.assertEqual(result["cases"]["case-1"]["pass_rate"], 2 / 3)
        self.assertAlmostEqual(result["cost_per_accepted"], .15)
        self.assertEqual(result["usage"]["tokens"], 30)
        runs[0]["usage"]["cost"] = None
        runs[0]["usage"]["tokens"] = None
        result = w.stability(["case-1"], 3, runs)
        self.assertIsNone(result["cost_per_accepted"])
        self.assertIsNone(result["usage"]["tokens"])
        self.assertIsNone(w.stability(["case-1"], 1, [self.make_run(4, False)])["cost_per_accepted"])

    def test_stability_stale_revision_cannot_pass(self):
        runs = [self.make_run(1), self.make_run(2)]
        for run in runs:
            run["cases"][0]["revision"] = "stale-revision"
        result = w.stability(["case-1"], 2, runs)
        self.assertEqual(result["status"], "unstable")
        self.assertEqual(result["accepted_runs"], 0)
        self.assertEqual(result["cases"]["case-1"]["pass_rate"], 0)
        self.assertIsNone(result["cost_per_accepted"])
        del runs[0]["source_revision"]
        with self.assertRaises(w.Invalid):
            w.validate(runs[0])

    def test_stability_rejects_false_repeats_and_incomparable_runs(self):
        mutations = [lambda r: r.update(cache_enabled=True), lambda r: r.update(live=False),
                     lambda r: r.update(invocation_id="invocation-1"), lambda r: r.update(invocation_id=" invocation-1 "),
                     lambda r: r.update(trace_hash=w.digest(1)),
                     lambda r: r["observed"].update(model=None), lambda r: r["observed"].update(effort="different"),
                     lambda r: r["observed"].update(version="different"), lambda r: r.update(source_hash="f" * 64),
                     lambda r: r.update(fixtures_hash="f" * 64), lambda r: r.update(source_revision="different"), lambda r: r["cases"][0].update(id="replacement")]
        for mutate in mutations:
            a, b = self.make_run(1), self.make_run(2)
            mutate(b)
            with self.assertRaises(w.Invalid):
                w.stability(["case-1"], 2, [a, b])
        for catalog in ([], ["case-1", "case-1"]):
            with self.assertRaises(w.Invalid):
                w.stability(catalog, 1, [self.make_run(1)])

    def test_stability_cli_distinguishes_invalid_insufficient_and_unstable(self):
        with tempfile.TemporaryDirectory() as directory:
            cases = Path(directory) / "cases.json"
            cases.write_text(json.dumps(["case-1"]), encoding="utf-8")

            def assess(minimum, runs):
                return self.cli(["stability", "--required", str(cases), "--min-repeats", str(minimum), "-"],
                                json.dumps(runs))

            first = self.make_run(1)
            second = self.make_run(2)
            for minimum, runs, missing in ((1, [first], 1), (3, [first, second], 1)):
                with self.subTest(minimum=minimum):
                    code, result = assess(minimum, runs)
                    self.assertEqual((code, result["status"]), (1, "insufficient"))
                    self.assertEqual(result["repeats"], len(runs))
                    self.assertEqual(result["missing_repeats"], missing)
                    self.assertEqual(result["cases"]["case-1"]["pass_rate"], 1)
            for value in ("unknown", None):
                with self.subTest(model=value):
                    incomplete = dict(first, observed=dict(first["observed"], model=value))
                    code, result = assess(2, [incomplete])
                    self.assertEqual((code, result["status"]), (2, "error"))
                    self.assertIn("observed.model", result["error"])
            malformed = dict(first, version=True)
            duplicate = dict(second, trace_hash=first["trace_hash"])
            for runs, diagnostic in (([malformed], "version"), ([first, duplicate], "duplicate trace_hash")):
                with self.subTest(diagnostic=diagnostic):
                    code, result = assess(3, runs)
                    self.assertEqual((code, result["status"]), (2, "error"))
                    self.assertIn(diagnostic, result["error"])
            code, result = assess(2, [first, second])
            self.assertEqual((code, result["status"]), (0, "stable"))
            code, result = assess(2, [first, self.make_run(2, False)])
            self.assertEqual((code, result["status"]), (1, "unstable"))
            self.assertEqual(result["cases"]["case-1"],
                             {"pass_rate": 0.5, "flips": 1, "all_repeats_pass": False})

    def test_stability_rejects_placeholder_facts_but_reads_legacy_records(self):
        with tempfile.TemporaryDirectory() as directory:
            cases = Path(directory) / "cases.json"
            cases.write_text(json.dumps(["case-1"]), encoding="utf-8")

            def assess(runs):
                return self.cli(["stability", "--required", str(cases), "--min-repeats", "2", "-"],
                                json.dumps(runs))

            first = self.make_run(1)
            unknown_source = copy.deepcopy(first)
            unknown_source["source_revision"] = unknown_source["cases"][0]["revision"] = "unknown"
            mutations = [(unknown_source, "source_revision")]
            for key, value in (("id", "unknown"), ("invocation_id", "TBD"),
                               ("trace_hash", "0" * 64), ("source_hash", "0" * 64),
                               ("fixtures_hash", "0" * 64), ("artifacts", {"trace": "0" * 64})):
                mutations.append((dict(first, **{key: value}), key))
            for key, value in (("tools", ["unknown"]), ("tools", ["read-file", " <other>"]),
                               ("model", " Unknown "), ("harness", "TBD"), ("permission", "<actual scope>")):
                mutations.append((dict(first, observed=dict(first["observed"], **{key: value})), "observed." + key))
            for incomplete, diagnostic in mutations:
                with self.subTest(diagnostic=diagnostic, run=incomplete):
                    self.assertEqual(w.validate(incomplete), incomplete)
                    code, result = assess([incomplete])
                    self.assertEqual((code, result["status"]), (2, "error"))
                    self.assertIn(diagnostic, result["error"])

            second = self.make_run(2)
            for run in (first, second):
                run["observed"]["tools"] = []  # Observed absence is a real tool set.
            code, result = assess([first, second])
            self.assertEqual((code, result["status"]), (0, "stable"))
            second["cases"][0]["evidence"] = [" <test log>"]
            code, result = assess([first, second])
            self.assertEqual((code, result["status"]), (1, "unstable"))
            self.assertEqual(result["accepted_runs"], 1)

    def test_delegation_capabilities_and_modernization_receipts(self):
        d = w.template("delegation")
        d["available_capabilities"] = d["required_capabilities"][:]
        self.assertTrue(w.assessment(d)["ready"])
        d["method"] = "agent"
        self.assertFalse(w.assessment(d)["ready"])
        m = w.template("modernization")
        m.update(pilot="synthetic component", baseline_revision="baseline-1", candidate_revision="synthetic-revision", input_hash=w.digest("synthetic-input"), rollback="restore baseline-1",
                 rollback_verified=True, baseline_evidence=["synthetic-baseline-result"])
        m["parity_checks"][0].update(status="pass", executed=1, evidence=["synthetic-parity-result"])
        m["checkpoints"][0].update(approved=True, evidence=["synthetic-review"])
        self.assertTrue(w.assessment(m)["ready"])
        for mutate in (lambda x: x.update(rollback="TODO"),
                       lambda x: x["checkpoints"][0].update(evidence=["TODO"]),
                       lambda x: x["parity_checks"][0].update(evidence=["TODO"]),
                       lambda x: x.update(input_hash="0" * 64),
                       lambda x: x["parity_checks"][0].update(revision="stale")):
            changed = copy.deepcopy(m)
            mutate(changed)
            self.assertFalse(w.assessment(changed)["ready"])

    def test_missing_nullable_attempt_fields_are_json_errors(self):
        t = self.task()
        for key in ("previous_attempt_digest", "review"):
            a = self.attempt(t)
            del a[key]
            with self.assertRaises(w.Invalid):
                w.next_action(t, [a])
            code, result = self.cli(["validate", "-"], json.dumps(a))
            self.assertEqual(code, 2)
            self.assertEqual(result["status"], "error")
            self.assertIn(key, result["error"])

    def test_cli_json_errors_and_stdin(self):
        code, result = self.cli(["validate", "-"], json.dumps(self.task()))
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "valid")
        task = self.task()
        compact = json.dumps(task, sort_keys=True, separators=(',', ':'))
        formatted = json.dumps(dict(reversed(list(task.items()))), indent=4)
        self.assertNotEqual(hashlib.sha256(compact.encode()).hexdigest(),
                            hashlib.sha256(formatted.encode()).hexdigest())
        compact_code, compact_result = self.cli(['validate', '-'], compact)
        formatted_code, formatted_result = self.cli(['validate', '-'], formatted)
        self.assertEqual((compact_code, formatted_code), (0, 0))
        self.assertEqual(compact_result['digest'], formatted_result['digest'])
        with tempfile.TemporaryDirectory() as directory:
            history = Path(directory) / 'history.json'
            history.write_text('[]', encoding='utf-8')
            for required, action in (('src/a.py', 'stop'), ('src', 'continue')):
                with self.subTest(required_scope=required):
                    task['authority']['required_read_scope'] = [required]
                    code, result = self.cli(['next', '--task', '-', '--history', str(history)],
                                            json.dumps(task))
                    self.assertEqual((code, result['action']), (0, action))
                    self.assertEqual(result['reasons'], ['missing_authority'] if action == 'stop' else [])
        for args, raw in ((["nonsense"], ""), (["validate", "-"], '{"version":1,"version":1}'),
                          (["validate", "-"], '{"version":NaN}'), (["validate", "-"], '[]'),
                          (["next", "--task", "-", "--history", "-"], "{}")):
            code, result = self.cli(args, raw)
            self.assertEqual(code, 2)
            self.assertEqual(result["status"], "error")


if __name__ == "__main__":
    unittest.main()
