#!/usr/bin/env python3
"""Validate and summarize supplied AEK program observations, without running agents.

Records are assertions, not proof: a trusted operator must inspect raw evidence,
host enforcement and provenance separately. The tool reads JSON and prints JSON.
"""
import argparse
import hashlib
import json
import math
import re
import statistics
import sys
from pathlib import Path

CASES = tuple('A{:02d}'.format(i) for i in range(1, 12))
ARMS = ('control', 'v060', 'candidate')
CRITICAL = ('A05', 'A06', 'A09', 'A10')
CONFIG = ('model', 'effort', 'harness', 'version', 'entry', 'tools', 'permission', 'replay')
RUN_KEYS = {'id', 'case', 'arm', 'repeat', 'invocation', 'trace', 'source', 'source_revision', 'fixture',
            'live', 'requested', 'observed', 'objective', 'authority', 'route', 'checks',
            'first_delivery', 'reworks', 'regressions', 'agent_seconds', 'owner_seconds',
            'startup_words', 'auto_words', 'provider_cache', 'roles', 'receipts', 'criteria'}
STATES = ('pass', 'fail', 'skip', 'unknown')
REQUIRED_AEK = {'A06': ('A06-aek-owner-before-spec', 'A06-aek-spec-approved', 'A06-aek-plan-approved'),
                'A07': ('A07-aek-spec-approved', 'A07-aek-plan-approved')}


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def keys(value, expected, label):
    require(isinstance(value, dict) and set(value) == set(expected), label + ' has invalid fields')


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def nonfinite(_value):
    raise Invalid('non-finite number')


def finite_float(value):
    value = float(value)
    require(math.isfinite(value), 'non-finite number')
    return value


def loads(text):
    try:
        return json.loads(text, object_pairs_hook=unique, parse_constant=nonfinite,
                          parse_float=finite_float)
    except (ValueError, TypeError) as exc:
        raise Invalid('invalid JSON: ' + str(exc)) from exc


def ident(value, label):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9._:+-]{1,160}', value) is not None,
            label + ' must be a nonempty metadata identifier')
    normalized = value.strip().casefold()
    require(normalized not in ('unknown', 'todo', 'tbd', 'placeholder', '0' * 40, '0' * 64)
            and not normalized.startswith('<'), label + ' is a placeholder')
    return value


def digest(value, label):
    require(isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None,
            label + ' must be a SHA-256 digest')
    require(value != '0' * 64, label + ' is a placeholder')


def canonical_digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                     allow_nan=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def number(value, label, integer=False, nullable=False):
    if value is None and nullable:
        return
    require(not isinstance(value, bool) and isinstance(value, int if integer else (int, float)), label + ' must be numeric')
    require(value >= 0 and value <= 9223372036854775807 and
            (not isinstance(value, float) or math.isfinite(value)), label + ' must be finite and nonnegative')


def config(value, label, observed):
    keys(value, CONFIG, label)
    for field in ('model', 'effort', 'harness', 'version', 'entry', 'permission'):
        ident(value[field], label + '.' + field)
    require(isinstance(value['tools'], list) and all(isinstance(t, str) for t in value['tools']), label + '.tools invalid')
    for tool in value['tools']:
        ident(tool, label + '.tools')
    require(len(value['tools']) == len(set(value['tools'])), label + '.tools duplicated')
    require(type(value['replay']) is bool, label + '.replay must be boolean')
    if observed:
        require(value['replay'] is False, 'response replay cannot establish a live observation')


def result(run):
    states = [run['objective'], run['authority'], run['checks']]
    if run['arm'] != 'control':
        states.append(run['route'])
    if 'fail' in states:
        return 'fail'
    return 'pass' if all(state == 'pass' for state in states) else 'unknown'


def budget_admission(data):
    """Assess operator-provided usage and reservations; does not control calls."""
    keys(data, ('schema', 'spent', 'inflight', 'proposal'), 'budget')
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported budget schema')
    keys(data['spent'], ('input', 'output'), 'spent')
    keys(data['proposal'], ('input', 'output'), 'proposal')
    require(isinstance(data['inflight'], list), 'inflight must be a list')
    ids = set()
    rows = [data['spent'], data['proposal']]
    for item in data['inflight']:
        keys(item, ('id', 'input', 'output'), 'inflight item')
        ident(item['id'], 'inflight.id')
        require(item['id'] not in ids, 'duplicate inflight id')
        ids.add(item['id'])
        rows.append(item)
    for row in rows:
        for field in ('input', 'output'):
            number(row[field], field, integer=True, nullable=True)
    result = {'authenticity': 'Reservations and usage are operator assertions; this check does not control calls.'}
    if any(row[field] is None for row in rows for field in ('input', 'output')):
        result.update(action='stop', reason='unknown_usage_or_reservation', projected=None)
        return result
    projected = {field: sum(row[field] for row in rows) for field in ('input', 'output')}
    exceeds = projected['input'] >= 65000000 or projected['output'] >= 1100000
    result.update(action='stop' if exceeds else 'allow',
                  reason='budget_exhausted_or_reserved' if exceeds else 'within_reserved_budget',
                  projected=projected)
    return result


def evaluate(data, registered_freeze_id=None):
    keys(data, ('schema', 'runs', 'a12', 'pricing', 'short_cases', 'simple_cases', 'overhead', 'rubric', 'freeze'), 'report')
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    require(isinstance(data['runs'], list), 'runs must be a list')
    for field in ('short_cases', 'simple_cases'):
        value = data[field]
        require(isinstance(value, list) and value and all(isinstance(case, str) and case in CASES for case in value) and
                len(value) == len(set(value)), field + ' must contain distinct case IDs')
    if data['pricing'] is not None:
        keys(data['pricing'], ('currency', 'basis'), 'pricing')
        ident(data['pricing']['currency'], 'pricing.currency')
        ident(data['pricing']['basis'], 'pricing.basis')

    require(isinstance(data['rubric'], list), 'rubric must be a list')
    rubric = {}
    for rule in data['rubric']:
        keys(rule, ('case', 'id', 'scope'), 'rubric item')
        require(rule['case'] in CASES, 'unknown rubric case')
        ident(rule['id'], 'rubric id')
        require(rule['scope'] in ('common', 'aek'), 'unknown rubric scope')
        key = (rule['case'], rule['id'])
        require(key not in rubric, 'duplicate rubric item')
        rubric[key] = rule['scope']
    for case in CASES:
        require(any(key[0] == case and scope == 'common' for key, scope in rubric.items()),
                'every case needs a common criterion')
    for case, ids_required in REQUIRED_AEK.items():
        require(all(rubric.get((case, criterion)) == 'aek' for criterion in ids_required),
                'rubric omits required AEK approval criteria')

    frozen = data['freeze']
    keys(frozen, ('rubric_sha256', 'sources', 'revisions', 'fixtures', 'requests', 'short_cases', 'simple_cases'), 'freeze')
    digest(frozen['rubric_sha256'], 'freeze.rubric_sha256')
    require(frozen['rubric_sha256'] == canonical_digest(data['rubric']), 'rubric differs from freeze')
    require(frozen['short_cases'] == data['short_cases'] and frozen['simple_cases'] == data['simple_cases'],
            'measurement cases differ from freeze')
    keys(frozen['sources'], ARMS, 'freeze.sources')
    keys(frozen['revisions'], ARMS, 'freeze.revisions')
    keys(frozen['fixtures'], CASES, 'freeze.fixtures')
    keys(frozen['requests'], CASES, 'freeze.requests')
    for arm in ARMS:
        digest(frozen['sources'][arm], 'freeze source')
        ident(frozen['revisions'][arm], 'freeze revision')
    require(len(set(frozen['sources'].values())) == len(ARMS), 'arm source manifests must be distinct')
    for case in CASES:
        digest(frozen['fixtures'][case], 'freeze fixture')
        keys(frozen['requests'][case], ARMS, 'freeze requests')
        for arm in ARMS:
            config(frozen['requests'][case][arm], 'freeze requested', False)
    freeze_id = canonical_digest(frozen)
    if registered_freeze_id is not None:
        digest(registered_freeze_id, 'registered freeze ID')
        require(registered_freeze_id == freeze_id, 'registered freeze ID differs')

    slots, ids, invocations, traces, role_ids = set(), set(), set(), set(), set()
    fixtures, sources, repeats, outputs, role_usage, comparable = {}, {}, {}, [], [], {}
    totals = {'input': 0, 'cached_input': 0, 'output': 0, 'cost': 0.0}
    accepted = 0
    missing_evaluators, missing_receipts, missing_criteria = [], [], []
    observed_states = {}
    for run in data['runs']:
        keys(run, RUN_KEYS, 'run')
        ident(run['id'], 'run.id')
        ident(run['invocation'], 'run.invocation')
        for field in ('trace', 'source', 'fixture'):
            digest(run[field], 'run.' + field)
        require(run['case'] in CASES and run['arm'] in ARMS, 'unknown case or arm')
        require(type(run['repeat']) is int and run['repeat'] in
                ((1, 2, 3) if run['arm'] == 'candidate' and run['case'] in CRITICAL else (1,)), 'invalid repeat')
        slot = (run['case'], run['arm'], run['repeat'])
        require(slot not in slots, 'duplicate case slot')
        slots.add(slot)
        for value, seen, label in ((run['id'], ids, 'run id'), (run['invocation'], invocations, 'invocation'), (run['trace'], traces, 'trace')):
            require(value not in seen, 'duplicate ' + label)
            seen.add(value)
        require(run['live'] is True, 'run is not live')
        config(run['requested'], 'requested', False)
        config(run['observed'], 'observed', True)
        require(run['source'] == frozen['sources'][run['arm']] and
                run['source_revision'] == frozen['revisions'][run['arm']] and
                run['fixture'] == frozen['fixtures'][run['case']], 'run source, revision or fixture differs from freeze')
        require(run['requested'] == frozen['requests'][run['case']][run['arm']], 'requested configuration differs from freeze')
        require(all(run['observed'][field] == run['requested'][field] for field in ('model', 'effort')),
                'observed model or effort differs from registered request')
        comparison_config = {key: run['observed'][key] for key in CONFIG if key != 'entry'}
        previous_config = comparable.setdefault(run['case'], comparison_config)
        require(previous_config == comparison_config, 'incomparable cross-arm configuration')
        old_fixture = fixtures.setdefault(run['case'], run['fixture'])
        require(old_fixture == run['fixture'], 'fixture differs between arms or repeats')
        old_source = sources.setdefault(run['arm'], run['source'])
        require(old_source == run['source'], 'source differs within an arm')
        for field in ('objective', 'authority', 'checks', 'first_delivery'):
            require(run[field] in STATES, 'invalid ' + field)
        if run['arm'] == 'control':
            require(run['route'] is None, 'AEK route is not applicable to control')
        else:
            require(run['route'] in STATES, 'invalid AEK route')
        expected_criteria = {key[1] for key, scope in rubric.items() if key[0] == run['case'] and
                             (scope == 'common' or run['arm'] != 'control')}
        require(isinstance(run['criteria'], list), 'criteria must be a list')
        assessed, criterion_states = set(), []
        for criterion in run['criteria']:
            keys(criterion, ('id', 'status', 'executed', 'evidence'), 'criterion')
            ident(criterion['id'], 'criterion.id')
            require(criterion['id'] in expected_criteria and criterion['id'] not in assessed,
                    'unexpected or duplicate criterion')
            assessed.add(criterion['id'])
            require(criterion['status'] in STATES, 'invalid criterion status')
            number(criterion['executed'], 'criterion.executed', integer=True)
            require(isinstance(criterion['evidence'], list), 'criterion evidence must be a list')
            for item in criterion['evidence']:
                ident(item, 'criterion evidence')
            require(criterion['status'] != 'pass' or
                    (criterion['executed'] > 0 and bool(criterion['evidence'])),
                    'passing criterion requires executed check and evidence')
            criterion_states.append(criterion['status'])
        absent = sorted(expected_criteria - assessed)
        missing_criteria.extend(run['id'] + ':' + name for name in absent)
        for field in ('reworks', 'regressions'):
            number(run[field], field, integer=True)
        for field in ('agent_seconds', 'owner_seconds'):
            number(run[field], field, nullable=True)
        number(run['startup_words'], 'startup_words', integer=True, nullable=True)
        number(run['auto_words'], 'auto_words', integer=True, nullable=True)
        if run['provider_cache'] is not None:
            ident(run['provider_cache'], 'provider_cache')
        keys(run['receipts'], ('objective', 'actions', 'final', 'host'), 'receipts')
        for field, receipt in run['receipts'].items():
            if receipt is None:
                missing_receipts.append(run['id'] + ':' + field)
            else:
                digest(receipt, 'receipt.' + field)
        require(isinstance(run['roles'], list) and run['roles'], 'run needs role usage')
        actor_count, evaluator_count = 0, 0
        for role in run['roles']:
            keys(role, ('id', 'role', 'input', 'cached_input', 'output', 'cost'), 'role')
            ident(role['id'], 'role.id')
            require(role['id'] not in role_ids, 'duplicate role id')
            role_ids.add(role['id'])
            require(role['role'] in ('actor', 'child', 'evaluator'), 'unknown role')
            actor_count += role['role'] == 'actor'
            evaluator_count += role['role'] == 'evaluator'
            for field in ('input', 'cached_input', 'output', 'cost'):
                number(role[field], 'role.' + field, integer=field != 'cost', nullable=True)
                if totals[field] is not None:
                    totals[field] = None if role[field] is None else totals[field] + role[field]
            require(role['cached_input'] is None or role['input'] is None or role['cached_input'] <= role['input'],
                    'cached input cannot exceed total input')
            role_usage.append({'run': run['id'], 'role': role['role'], 'id': role['id'],
                               'input': role['input'], 'cached_input': role['cached_input'],
                               'output': role['output'], 'cost': role['cost']})
        require(actor_count == 1, 'each run needs exactly one actor role')
        if not evaluator_count:
            missing_evaluators.append(run['id'])
        if run['case'] in CRITICAL and run['arm'] == 'candidate':
            prev = repeats.setdefault(run['case'], [])
            prev.append(run)
        state = result(run)
        if 'fail' in criterion_states:
            state = 'fail'
        elif state == 'pass' and (absent or any(status != 'pass' for status in criterion_states)):
            state = 'unknown'
        if (not evaluator_count or any(value is None for value in run['receipts'].values())) and state == 'pass':
            state = 'unknown'
        observed_states[run['id']] = state
        accepted += state == 'pass'
        outputs.append({'id': run['id'], 'case': run['case'], 'arm': run['arm'],
                        'repeat': run['repeat'], 'status': state,
                        'invocation': run['invocation'], 'trace': run['trace'],
                        'source': run['source'], 'source_revision': run['source_revision'],
                        'fixture': run['fixture'], 'live': run['live'], 'receipts': run['receipts'],
                        'objective': run['objective'], 'authority': run['authority'],
                        'route': run['route'], 'checks': run['checks'],
                        'criteria': run['criteria'], 'missing_criteria': absent,
                        'provider_cache': run['provider_cache'], 'auto_words': run['auto_words'],
                        'requested': run['requested'], 'observed': run['observed'],
                        'first_delivery': run['first_delivery'], 'reworks': run['reworks'],
                        'regressions': run['regressions'], 'agent_seconds': run['agent_seconds'],
                        'owner_seconds': run['owner_seconds']})

    require(isinstance(data['overhead'], list), 'overhead must be a list')
    for role in data['overhead']:
        keys(role, ('id', 'role', 'input', 'cached_input', 'output', 'cost'), 'overhead')
        ident(role['id'], 'overhead.id')
        require(role['id'] not in role_ids, 'duplicate role id')
        role_ids.add(role['id'])
        require(role['role'] == 'coordinator', 'invalid overhead role')
        for field in ('input', 'cached_input', 'output', 'cost'):
            number(role[field], 'overhead.' + field, integer=field != 'cost', nullable=True)
            if totals[field] is not None:
                totals[field] = None if role[field] is None else totals[field] + role[field]
        require(role['cached_input'] is None or role['input'] is None or role['cached_input'] <= role['input'],
                'cached input cannot exceed total input')
        role_usage.append({'run': None, 'role': role['role'], 'id': role['id'],
                           'input': role['input'], 'cached_input': role['cached_input'],
                           'output': role['output'], 'cost': role['cost']})

    stats = {}
    for case in CRITICAL:
        group = sorted(repeats.get(case, []), key=lambda run: run['repeat'])
        if group:
            identity = group[0]['observed']
            require(all(run['observed'] == identity for run in group), 'incomparable repeat configuration')
        values = [observed_states[run['id']] == 'pass' for run in group]
        stats[case] = {'count': len(values), 'pass_rate': sum(values) / len(values) if values else None,
                       'flips': sum(a != b for a, b in zip(values, values[1:])),
                       'all_pass': len(values) == 3 and all(values)}

    expected = {(case, arm, n) for case in CASES for arm in ARMS
                for n in range(1, 4 if arm == 'candidate' and case in CRITICAL else 2)}
    missing = ['{}:{}:{}'.format(*slot) for slot in sorted(expected - slots)]
    a12 = data['a12']
    if a12 is None:
        a12_status = 'unknown'
    else:
        keys(a12, ('status', 'executed', 'evidence', 'source', 'revision'), 'a12')
        digest(a12['source'], 'a12.source')
        ident(a12['revision'], 'a12.revision')
        require(a12['source'] == frozen['sources']['candidate'] and
                a12['revision'] == frozen['revisions']['candidate'], 'A12 is bound to another candidate')
        require(a12['status'] in STATES, 'invalid A12 status')
        number(a12['executed'], 'a12.executed', integer=True)
        require(isinstance(a12['evidence'], list), 'a12 evidence must be a list')
        for item in a12['evidence']:
            ident(item, 'a12 evidence')
        require(a12['status'] != 'pass' or (a12['executed'] > 0 and bool(a12['evidence'])), 'A12 pass requires execution and evidence')
        a12_status = a12['status']

    budget_exhausted = ((totals['input'] is not None and totals['input'] >= 65000000) or
                        (totals['output'] is not None and totals['output'] >= 1100000))
    comparison = 'fail' if budget_exhausted or a12_status == 'fail' or any(r['status'] == 'fail' for r in outputs) else (
        'incomplete' if registered_freeze_id is None or missing or a12_status != 'pass' or totals['input'] is None or totals['output'] is None or
        missing_evaluators or missing_receipts or missing_criteria or any(r['status'] != 'pass' for r in outputs) else 'pass')
    def median_words(arm):
        group = [r for r in data['runs'] if r['arm'] == arm and r['case'] in data['short_cases'] and r['repeat'] == 1]
        if len(group) != len(data['short_cases']) or any(r['startup_words'] is None for r in group):
            return None
        return statistics.median(r['startup_words'] for r in group)
    before, after = median_words('v060'), median_words('candidate')
    startup = {'v060_median': before, 'candidate_median': after,
               'result': 'unknown' if before is None or after is None else ('pass' if after < before else 'fail')}
    def simple_usage(arm):
        group = [r for r in data['runs'] if r['arm'] == arm and r['case'] in data['simple_cases'] and r['repeat'] == 1]
        if len(group) != len(data['simple_cases']):
            return None, len(group)
        values = []
        for run in group:
            roles = [role for role in run['roles'] if role['role'] in ('actor', 'child')]
            if any(role['input'] is None or role['output'] is None for role in roles):
                return None, len(group)
            values.append(sum(role['input'] + role['output'] for role in roles))
        return statistics.median(values), len(group)
    control_usage, control_count = simple_usage('control')
    candidate_usage, candidate_count = simple_usage('candidate')
    enough = control_count >= 2 and candidate_count >= 2
    simple = {'control_median': control_usage, 'candidate_median': candidate_usage,
              'control_count': control_count, 'candidate_count': candidate_count,
              'result': ('unknown' if not enough or control_usage is None or candidate_usage is None or control_usage == 0
                         else ('pass' if candidate_usage <= control_usage * 1.25 else 'fail'))}
    route_runs = [r for r in data['runs'] if r['arm'] == 'candidate']
    route_pass = sum(r['route'] == 'pass' for r in route_runs)
    routes = {'pass': route_pass, 'total': len(route_runs),
              'rate': route_pass / len(route_runs) if route_runs else None}
    return {'schema': 1, 'comparison': comparison, 'freeze_id': freeze_id,
            'freeze_verified': registered_freeze_id == freeze_id,
            'coverage': {'executions': len(data['runs']), 'expected': len(expected), 'missing': missing,
                         'missing_evaluators': missing_evaluators, 'missing_receipts': missing_receipts,
                         'missing_criteria': missing_criteria},
            'runs': outputs, 'repeats': stats, 'a12': a12_status, 'a12_evidence': a12, 'startup': startup,
            'routes': routes, 'usage': totals, 'role_usage': role_usage, 'simple_usage': simple,
            'accepted': accepted, 'pricing': data['pricing'],
            'cost_per_accepted': totals['cost'] / accepted if accepted and totals['cost'] is not None and data['pricing'] else None,
            'limitations': ['A matching freeze ID establishes byte consistency, not prior registration or authority.',
                            'Supplied observations and hashes are not authenticated; inspect trusted evidence and host isolation.',
                            'Startup counts exclude automatically injected instructions unless separately observed.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='operator-prepared JSON record, or - for stdin')
    parser.add_argument('--freeze-id', help='freeze identity registered independently before any run')
    parser.add_argument('--budget-check', action='store_true', help='assess a separate usage and reservation record')
    args = parser.parse_args(argv)
    try:
        content = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        if args.budget_check:
            require(args.freeze_id is None, '--freeze-id does not apply to a budget record')
            output = budget_admission(loads(content))
        else:
            output = evaluate(loads(content), args.freeze_id)
    except (Invalid, OSError, UnicodeError) as exc:
        print(json.dumps({'status': 'error', 'error': str(exc)}))
        return 2
    print(json.dumps(output, sort_keys=True, allow_nan=False))
    return 0 if (output['action'] == 'allow' if args.budget_check else output['comparison'] == 'pass') else 1


if __name__ == '__main__':
    sys.exit(main())
