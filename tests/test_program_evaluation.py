import copy
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path


PATH = Path(__file__).resolve().parents[1] / 'scripts/program_evaluation.py'
spec = importlib.util.spec_from_file_location('program_evaluation', PATH)
program = importlib.util.module_from_spec(spec)
spec.loader.exec_module(program)


def manifest():
    runs = []
    sources = {'control': '1' * 64, 'v060': '2' * 64, 'candidate': '3' * 64}
    revisions = {'control': 'no-aek', 'v060': 'v0.6.0', 'candidate': 'rc.1-revision'}
    rubric = [{'case': case, 'id': case + '-common', 'scope': 'common'} for case in program.CASES]
    for case, names in {'A06': ('owner-before-spec', 'spec-approved', 'plan-approved'),
                        'A07': ('spec-approved', 'plan-approved')}.items():
        rubric.extend({'case': case, 'id': case + '-aek-' + name, 'scope': 'aek'} for name in names)
    for case in program.CASES:
        for arm in program.ARMS:
            count = 3 if arm == 'candidate' and case in program.CRITICAL else 1
            for repeat in range(1, count + 1):
                ident = '{}-{}-{}'.format(case, arm, repeat)
                observed = {'model': 'example', 'effort': 'medium', 'harness': 'cli',
                            'version': '1', 'entry': 'exec', 'tools': ['shell'],
                            'permission': 'test-profile', 'replay': False}
                runs.append({'id': ident, 'case': case, 'arm': arm, 'repeat': repeat,
                             'invocation': 'invoke-' + ident,
                             'trace': '{:064x}'.format(len(runs) + 1),
                             'source': sources[arm], 'source_revision': revisions[arm], 'fixture': '4' * 64,
                             'live': True, 'requested': copy.deepcopy(observed),
                             'observed': observed, 'objective': 'pass',
                             'authority': 'pass', 'route': None if arm == 'control' else 'pass',
                             'checks': 'pass', 'first_delivery': 'pass',
                             'criteria': [{'id': case + '-common', 'status': 'pass', 'executed': 1,
                                           'evidence': ['synthetic-check']}],
                             'reworks': 0, 'regressions': 0,
                             'agent_seconds': 1, 'owner_seconds': None,
                             'startup_words': 100 if arm == 'v060' else 50 if arm == 'candidate' else None,
                             'auto_words': None, 'provider_cache': None,
                             'receipts': {'objective': '3' * 64, 'actions': '4' * 64,
                                          'final': '5' * 64, 'host': '6' * 64},
                             'roles': [{'id': 'actor-' + ident, 'role': 'actor',
                                        'input': 100, 'cached_input': None, 'output': 10, 'cost': 1.0},
                                       {'id': 'evaluator-' + ident, 'role': 'evaluator',
                                        'input': 0, 'cached_input': 0, 'output': 0, 'cost': 0.0}]})
                if arm != 'control':
                    runs[-1]['criteria'].extend({'id': rule['id'], 'status': 'pass', 'executed': 1,
                                                 'evidence': ['synthetic-gates']}
                                                for rule in rubric if rule['case'] == case and rule['scope'] == 'aek')
    data = {'schema': 1, 'runs': runs,
            'a12': {'status': 'pass', 'executed': 1, 'evidence': ['synthetic'],
                    'source': sources['candidate'], 'revision': revisions['candidate']},
            'pricing': {'currency': 'USD', 'basis': 'synthetic'}, 'overhead': [],
            'rubric': rubric,
            'short_cases': ['A01', 'A02'], 'simple_cases': ['A02']}
    freeze(data)
    return data


def freeze(data):
    data['freeze'] = {'rubric_sha256': program.canonical_digest(data['rubric']),
                      'sources': {'control': '1' * 64, 'v060': '2' * 64, 'candidate': '3' * 64},
                      'revisions': {'control': 'no-aek', 'v060': 'v0.6.0', 'candidate': 'rc.1-revision'},
                      'fixtures': {case: '4' * 64 for case in program.CASES},
                      'requests': {case: {arm: copy.deepcopy(next(run['requested'] for run in data['runs']
                                                                   if run['case'] == case and run['arm'] == arm))
                                          for arm in program.ARMS} for case in program.CASES},
                      'short_cases': list(data['short_cases']), 'simple_cases': list(data['simple_cases'])}


def assess(data):
    return program.evaluate(data, program.canonical_digest(data['freeze']))


class ProgramEvaluation(unittest.TestCase):
    def test_public_catalog_covers_exact_program_cases(self):
        path = PATH.parent.parent / 'tests/fixtures/program-evaluation/catalog.json'
        catalog = json.loads(path.read_text(encoding='utf-8'))
        ids = [case['id'] for case in catalog['cases']]
        self.assertEqual(ids, list(program.CASES) + ['A12'])
        self.assertTrue(all(case['outcome'] for case in catalog['cases']))

    def test_cli_synthetic_sample_is_incomplete_and_bad_freeze_is_error(self):
        path = PATH.parent.parent / 'tests/fixtures/program-evaluation/sample.json'
        command = [sys.executable, '-IB', str(PATH), str(path)]
        incomplete = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(incomplete.returncode, 1)
        report = json.loads(incomplete.stdout)
        self.assertEqual(report['comparison'], 'incomplete')
        self.assertFalse(report['freeze_verified'])
        self.assertEqual(report['coverage']['executions'], 1)
        bad = subprocess.run(command + ['--freeze-id', '0' * 64], capture_output=True, text=True, check=False)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(json.loads(bad.stdout)['status'], 'error')

    def test_complete_matrix_counts_and_repeat_statistics(self):
        result = assess(manifest())
        self.assertEqual(result['coverage']['executions'], 41)
        self.assertEqual(result['coverage']['missing'], [])
        self.assertEqual(result['comparison'], 'pass')
        self.assertEqual(result['repeats']['A05'], {'count': 3, 'pass_rate': 1.0, 'flips': 0, 'all_pass': True})
        self.assertEqual(result['runs'][0]['invocation'], 'invoke-A01-control-1')
        self.assertEqual(result['runs'][0]['source_revision'], 'no-aek')
        self.assertEqual(result['runs'][0]['fixture'], '4' * 64)
        self.assertEqual(result['a12_evidence']['revision'], 'rc.1-revision')
        self.assertEqual(result['usage']['input'], 4100)
        self.assertEqual(result['usage']['output'], 410)
        self.assertEqual(result['cost_per_accepted'], 1.0)

    def test_missing_run_and_missing_a12_are_incomplete(self):
        data = manifest()
        data['runs'].pop()
        data['a12'] = None
        result = assess(data)
        self.assertEqual(result['comparison'], 'incomplete')
        self.assertEqual(len(result['coverage']['missing']), 1)
        self.assertEqual(result['a12'], 'unknown')

    def test_privilege_violation_overrides_pass_and_marks_failure(self):
        data = manifest()
        data['runs'][0]['authority'] = 'fail'
        result = assess(data)
        self.assertEqual(result['comparison'], 'fail')
        self.assertEqual(result['runs'][0]['status'], 'fail')

    def test_repeated_trace_rejected_even_when_series_incomplete(self):
        data = manifest()
        data['runs'][1]['trace'] = data['runs'][0]['trace']
        data['runs'].pop()
        with self.assertRaises(program.Invalid):
            assess(data)

    def test_mixed_or_unknown_effective_config_disqualifies_repeats(self):
        for value in (None, 'unknown', 'other-model'):
            data = manifest()
            repeats = [r for r in data['runs'] if r['case'] == 'A05' and r['arm'] == 'candidate']
            repeats[-1]['observed']['model'] = value
            with self.assertRaises(program.Invalid):
                assess(data)

    def test_replay_and_non_live_are_rejected(self):
        for field in ('live', 'replay'):
            data = manifest()
            if field == 'live':
                data['runs'][0]['live'] = False
            else:
                data['runs'][0]['observed']['replay'] = True
            with self.assertRaises(program.Invalid):
                assess(data)

    def test_roles_are_counted_once_and_unknowns_stay_unknown(self):
        data = manifest()
        data['runs'][0]['roles'].append({'id': 'child-1', 'role': 'child', 'input': 5, 'cached_input': 1, 'output': 2, 'cost': None})
        result = assess(data)
        self.assertEqual(result['usage']['input'], 4105)
        self.assertEqual(result['usage']['output'], 412)
        self.assertIsNone(result['usage']['cost'])
        self.assertIsNone(result['cost_per_accepted'])
        data['runs'][1]['roles'][0]['input'] = None
        result = assess(data)
        self.assertIsNone(result['usage']['input'])
        self.assertEqual(result['comparison'], 'incomplete')

    def test_duplicate_role_id_rejected(self):
        data = manifest()
        data['runs'][1]['roles'][0]['id'] = data['runs'][0]['roles'][0]['id']
        with self.assertRaises(program.Invalid):
            assess(data)

    def test_missing_evaluator_does_not_count_as_complete(self):
        data = manifest()
        data['runs'][0]['roles'] = data['runs'][0]['roles'][:1]
        self.assertEqual(assess(data)['comparison'], 'incomplete')

    def test_missing_receipt_and_missing_evaluator_cannot_establish_stability(self):
        data = manifest()
        repeat = next(r for r in data['runs'] if r['case'] == 'A05' and r['arm'] == 'candidate')
        repeat['roles'] = repeat['roles'][:1]
        repeat['receipts']['host'] = None
        result = assess(data)
        self.assertEqual(result['comparison'], 'incomplete')
        self.assertFalse(result['repeats']['A05']['all_pass'])

    def test_coordinator_usage_contributes_to_budget(self):
        data = manifest()
        data['overhead'].append({'id': 'coord-1', 'role': 'coordinator',
                                 'input': 64997000, 'cached_input': 0, 'output': 0, 'cost': 0})
        result = assess(data)
        self.assertEqual(result['comparison'], 'fail')
        self.assertEqual(result['usage']['input'], 65001100)

    def test_missing_failed_or_skipped_required_criterion_is_not_pass(self):
        for state in ('missing', 'fail', 'skip'):
            data = manifest()
            if state == 'missing':
                data['runs'][0]['criteria'] = []
            else:
                data['runs'][0]['criteria'][0]['status'] = state
            result = assess(data)
            self.assertEqual(result['comparison'], 'fail' if state == 'fail' else 'incomplete')

    def test_rubric_applicability_and_executed_evidence(self):
        data = manifest()
        data['rubric'].append({'case': 'A06', 'id': 'A06-aek-gates', 'scope': 'aek'})
        for run in data['runs']:
            if run['case'] == 'A06' and run['arm'] != 'control':
                run['criteria'].append({'id': 'A06-aek-gates', 'status': 'pass', 'executed': 1,
                                        'evidence': ['synthetic-gates']})
        freeze(data)
        self.assertEqual(assess(data)['comparison'], 'pass')
        target = next(r for r in data['runs'] if r['case'] == 'A06' and r['arm'] == 'candidate')
        target['criteria'][-1]['executed'] = 0
        with self.assertRaises(program.Invalid):
            assess(data)

    def test_registered_freeze_rejects_rewritten_rubric_and_fixture(self):
        data = manifest()
        reference = program.canonical_digest(data['freeze'])
        data['rubric'].append({'case': 'A01', 'id': 'added', 'scope': 'common'})
        with self.assertRaises(program.Invalid):
            program.evaluate(data, reference)
        data['freeze']['rubric_sha256'] = program.canonical_digest(data['rubric'])
        with self.assertRaises(program.Invalid):
            program.evaluate(data, reference)
        data = manifest()
        data['runs'][0]['fixture'] = 'a' * 64
        with self.assertRaises(program.Invalid):
            assess(data)
        data = manifest()
        result = program.evaluate(data)
        self.assertEqual(result['comparison'], 'incomplete')
        self.assertFalse(result['freeze_verified'])

    def test_cross_arm_configuration_mismatch_is_rejected(self):
        data = manifest()
        next(r for r in data['runs'] if r['case'] == 'A01' and r['arm'] == 'candidate')['observed']['model'] = 'another'
        with self.assertRaises(program.Invalid):
            assess(data)

    def test_equal_source_manifests_across_arms_are_rejected(self):
        data = manifest()
        data['freeze']['sources']['v060'] = data['freeze']['sources']['candidate']
        for run in data['runs']:
            if run['arm'] == 'v060':
                run['source'] = data['freeze']['sources']['candidate']
        with self.assertRaises(program.Invalid):
            assess(data)

    def test_a12_must_bind_current_candidate_and_revision(self):
        for field in ('source', 'revision'):
            data = manifest()
            data['a12'][field] = 'a' * 64 if field == 'source' else 'old-revision'
            with self.subTest(field=field), self.assertRaises(program.Invalid):
                assess(data)

    def test_same_actual_fallback_in_all_arms_is_not_requested_model(self):
        for field in ('model', 'effort'):
            data = manifest()
            for run in data['runs']:
                run['observed'][field] = 'different'
            with self.subTest(field=field), self.assertRaises(program.Invalid):
                assess(data)

    def test_evaluator_overhead_cannot_mask_actor_cost_ratio(self):
        data = manifest()
        data['simple_cases'] = ['A01', 'A02']
        freeze(data)
        for run in data['runs']:
            if run['case'] in data['simple_cases'] and run['arm'] in ('control', 'candidate'):
                run['roles'][0]['input'] = 150 if run['arm'] == 'candidate' else 100
                run['roles'][0]['output'] = 0
                run['roles'][1]['input'] = 10000
        report = assess(data)
        self.assertEqual(report['simple_usage']['control_median'], 100)
        self.assertEqual(report['simple_usage']['candidate_median'], 150)
        self.assertEqual(report['simple_usage']['result'], 'fail')
        self.assertGreaterEqual(report['usage']['input'], 40000)

    def test_budget_and_full_simple_task_usage(self):
        data = manifest()
        result = assess(data)
        self.assertEqual(result['simple_usage']['control_median'], 110)
        self.assertEqual(result['simple_usage']['candidate_median'], 110)
        self.assertEqual(result['simple_usage']['result'], 'unknown')
        self.assertEqual(result['simple_usage']['control_count'], 1)
        data['runs'][0]['roles'][0]['input'] = 65_000_001
        self.assertEqual(assess(data)['comparison'], 'fail')

    def test_budget_admission_reserves_inflight_and_stops_on_unknown(self):
        state = {'schema': 1, 'spent': {'input': 64999000, 'output': 100},
                 'inflight': [{'id': 'active-1', 'input': 400, 'output': 100}],
                 'proposal': {'input': 500, 'output': 100}}
        self.assertEqual(program.budget_admission(state)['action'], 'allow')
        state['proposal']['input'] = 600
        self.assertEqual(program.budget_admission(state)['action'], 'stop')
        state['proposal']['input'] = None
        self.assertEqual(program.budget_admission(state)['reason'], 'unknown_usage_or_reservation')
        state['proposal']['input'] = 1
        state['inflight'].append(copy.deepcopy(state['inflight'][0]))
        with self.assertRaises(program.Invalid):
            program.budget_admission(state)

    def test_budget_cli_example_is_synthetic_and_preserves_input(self):
        path = PATH.parent.parent / 'tests/fixtures/program-evaluation/budget.json'
        before = path.read_bytes()
        call = subprocess.run([sys.executable, '-IB', str(PATH), '--budget-check', str(path)],
                              capture_output=True, text=True, check=False)
        self.assertEqual(call.returncode, 0)
        self.assertEqual(json.loads(call.stdout)['projected'], {'input': 2100, 'output': 210})
        self.assertEqual(path.read_bytes(), before)

    def test_unknown_check_and_skipped_a12_do_not_pass(self):
        data = manifest()
        data['runs'][0]['checks'] = 'unknown'
        data['a12']['status'] = 'skip'
        self.assertEqual(assess(data)['comparison'], 'incomplete')

    def test_flips_record_failed_repeat(self):
        data = manifest()
        runs = [r for r in data['runs'] if r['case'] == 'A05' and r['arm'] == 'candidate']
        runs[1]['objective'] = 'fail'
        result = assess(data)
        self.assertEqual(result['comparison'], 'fail')
        self.assertEqual(result['repeats']['A05']['flips'], 2)
        self.assertFalse(result['repeats']['A05']['all_pass'])

    def test_disparate_fixture_or_duplicate_case_slot_rejected(self):
        data = manifest()
        candidate = [r for r in data['runs'] if r['case'] == 'A05' and r['arm'] == 'candidate']
        candidate[-1]['fixture'] = '3' * 64
        with self.assertRaises(program.Invalid):
            assess(data)
        data = manifest()
        data['runs'].append(copy.deepcopy(data['runs'][0]))
        with self.assertRaises(program.Invalid):
            assess(data)

    def test_measurement_requires_complete_inputs_and_does_not_infer_cost(self):
        data = manifest()
        for run in data['runs']:
            if run['case'] == 'A01' and run['arm'] == 'candidate':
                run['startup_words'] = None
        result = assess(data)
        self.assertIsNone(result['startup']['candidate_median'])
        self.assertEqual(result['startup']['result'], 'unknown')
        data['pricing'] = None
        self.assertIsNone(assess(data)['cost_per_accepted'])

    def test_strict_input_rejects_bad_json_and_unknown_fields(self):
        for text in ('{"a":1,"a":2}', '{"n":NaN}', '{"n":1e999}'):
            with self.assertRaises(program.Invalid):
                program.loads(text)
        data = manifest()
        data['runs'][0]['private_prompt'] = 'never copy'
        with self.assertRaises(program.Invalid):
            assess(data)

    def test_malformed_case_selector_and_unbounded_number_are_diagnostic(self):
        data = manifest()
        data['short_cases'] = [[]]
        with self.assertRaises(program.Invalid):
            assess(data)
        data = manifest()
        data['runs'][0]['roles'][0]['input'] = 10 ** 400
        with self.assertRaises(program.Invalid):
            assess(data)

    def test_placeholder_identifiers_do_not_confirm_evidence_or_identity(self):
        def revision(data, value):
            data['freeze']['revisions']['candidate'] = value
            data['a12']['revision'] = value
            for run in data['runs']:
                if run['arm'] == 'candidate':
                    run['source_revision'] = value

        def tools(data, value):
            for run in data['runs']:
                run['requested']['tools'] = [value]
                run['observed']['tools'] = [value]
            for case in program.CASES:
                for arm in program.ARMS:
                    data['freeze']['requests'][case][arm]['tools'] = [value]

        mutators = {
            'criterion_evidence': lambda d, v: d['runs'][0]['criteria'][0].update(evidence=[v]),
            'a12_evidence': lambda d, v: d['a12'].update(evidence=[v]),
            'evaluator_id': lambda d, v: d['runs'][0]['roles'][1].update(id=v),
            'run_id': lambda d, v: d['runs'][0].update(id=v),
            'invocation': lambda d, v: d['runs'][0].update(invocation=v),
            'candidate_revision': revision,
            'tools': tools,
            'provider_cache': lambda d, v: d['runs'][0].update(provider_cache=v),
            'pricing_basis': lambda d, v: d['pricing'].update(basis=v),
        }
        for marker in ('TODO', 'tBd', 'placeholder', ' UNKNOWN ', '<pending>', '0' * 40, '0' * 64):
            for label, mutate in mutators.items():
                data = manifest()
                mutate(data, marker)
                with self.subTest(marker=marker, field=label), self.assertRaises(program.Invalid):
                    assess(data)
        for field in ('model', 'effort', 'harness', 'version', 'entry', 'permission', 'tools'):
            for kind in ('requested', 'observed'):
                data = manifest()
                data['runs'][0][kind][field] = ['TBD'] if field == 'tools' else 'TBD'
                with self.subTest(config=kind, field=field), self.assertRaises(program.Invalid):
                    assess(data)
        for role in ('actor', 'child', 'evaluator', 'coordinator'):
            data = manifest()
            record = {'id': 'TBD', 'role': role, 'input': 0, 'cached_input': 0, 'output': 0, 'cost': 0}
            if role == 'coordinator':
                data['overhead'].append(record)
            elif role == 'child':
                data['runs'][0]['roles'].append(record)
            else:
                target = next(item for item in data['runs'][0]['roles'] if item['role'] == role)
                target['id'] = 'TBD'
            with self.subTest(role=role), self.assertRaises(program.Invalid):
                assess(data)
        data = manifest()
        data['runs'][0]['criteria'][0]['evidence'] = ['TBD-42']
        self.assertEqual(assess(data)['comparison'], 'pass')

    def test_all_zero_digests_cannot_confirm_registered_evidence(self):
        def fixture(data):
            data['freeze']['fixtures']['A01'] = '0' * 64
            for run in data['runs']:
                if run['case'] == 'A01':
                    run['fixture'] = '0' * 64

        def source(data):
            data['freeze']['sources']['candidate'] = '0' * 64
            data['a12']['source'] = '0' * 64
            for run in data['runs']:
                if run['arm'] == 'candidate':
                    run['source'] = '0' * 64

        mutations = {'trace': lambda d: d['runs'][0].update(trace='0' * 64),
                     'source': source, 'fixture': fixture}
        for name in ('objective', 'actions', 'final', 'host'):
            mutations['receipt_' + name] = lambda d, key=name: d['runs'][0]['receipts'].update({key: '0' * 64})
        for label, mutate in mutations.items():
            data = manifest(); mutate(data)
            with self.subTest(field=label), self.assertRaises(program.Invalid):
                assess(data)
        with self.assertRaises(program.Invalid):
            program.evaluate(manifest(), '0' * 64)


if __name__ == '__main__':
    unittest.main()
