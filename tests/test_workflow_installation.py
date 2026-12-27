"""Backward-compatible runtime packaging and actual installed workflow entry."""
import importlib.util
import hashlib
import json
import os
from pathlib import Path
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

CORE = Path(__file__).resolve().parents[1] / 'skills/agent-engineering-kit/core'
spec = importlib.util.spec_from_file_location('workflow_install_aek', CORE / 'aek.py')
aek = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aek)


# Direct links a reader needs at each decision. A link from a different
# procedure, even on the same page, cannot substitute for one of these.
ROUTER = 'ROUTES.md#task-router'
DIRECT = 'ROUTES.md#direct-work-and-small-change'
CHANGES = 'CONTRACT.md#workflow-for-changes'
DISCOVERY = 'CONTRACT.md#discovery-contract'
CONSENT = 'CONTRACT.md#simplification-consent'
TWO_PHASE = 'CONTRACT.md#two-phase-procedure'
GATE = 'WORKFLOW.md#feature-approval-check'
PLAN = 'WORKFLOW.md#execution-plan'
FEATURE = 'WORKFLOW.md#feature-in-two-phases'
BUGFIX = 'WORKFLOW.md#bugfix-with-red-test'
INTERVIEW = 'DOCUMENTATION.md#specification-interview'
READINESS = 'DOCUMENTATION.md#specification-readiness'
LOOPS = 'WORKFLOW.md#discovery-loops'
HANDOFF = 'CONTRACT.md#patch-handoff'
EXAMPLE = 'SPEC_EXAMPLE.md'
WORKED_INTERVIEW = 'DOCUMENTATION.md#worked-interview'
WORKED_PLAN = 'WORKFLOW.md#worked-plan'

PROCEDURE_LINKS = {
    'ENTRY.md': {ROUTER, 'CONTRACT.md#authority-and-trust'},
    ROUTER: {CHANGES, DISCOVERY, TWO_PHASE, GATE, LOOPS, FEATURE, INTERVIEW, BUGFIX, DIRECT,
             'ROUTES.md#named-skills', 'WORKFLOW.md#outcome-and-checkpoints'},
    DIRECT: {CONSENT, HANDOFF},
    'ROUTES.md#bugfix-with-red-test': {BUGFIX},
    'ROUTES.md#feature-in-two-phases': {FEATURE},
    'ROUTES.md#specification-interview': {INTERVIEW},
    CHANGES: {CONSENT, TWO_PHASE, DISCOVERY},
    CONSENT: {BUGFIX, INTERVIEW},
    TWO_PHASE: {INTERVIEW, READINESS, GATE, PLAN},
    DISCOVERY: {LOOPS},
    BUGFIX: {CONSENT, HANDOFF},
    FEATURE: {INTERVIEW, READINESS, GATE, PLAN, LOOPS},
    GATE: {TWO_PHASE, PLAN},
    INTERVIEW: {CHANGES, 'DOCUMENTATION.md#engineering-specification', READINESS, WORKED_INTERVIEW},
    'DOCUMENTATION.md#engineering-specification': {READINESS, 'SPEC_TEMPLATE.md', EXAMPLE},
    PLAN: {WORKED_PLAN},
    WORKED_INTERVIEW: {EXAMPLE, WORKED_PLAN},
    EXAMPLE: {WORKED_INTERVIEW, WORKED_PLAN},
    WORKED_PLAN: {EXAMPLE, WORKED_INTERVIEW},
    'MODES.md#setup-modes': {LOOPS},
    'MODES.md#audit': {LOOPS},
}


def section_bodies(text):
    """Index the core's ATX headings, stopping at the very next heading."""
    parts = re.split(r'^#{1,6} +(.+)$', text, flags=re.MULTILINE)
    for heading, body in zip(parts[1::2], parts[2::2]):
        anchor = re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-')
        yield anchor, body


def link_targets(filename, text):
    """Resolve same-page fragments and explicit filenames to the same target."""
    # A commented-out link or a literal Markdown example isn't navigable.
    prose = re.sub(r'<!--.*?-->|\x60{3}.*?\x60{3}|\x60[^\x60]*\x60', '', text, flags=re.DOTALL)
    for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)', prose):
        yield filename + link if link.startswith('#') else link


def missing_transitions(runtime):
    missing = set()
    for source, required in PROCEDURE_LINKS.items():
        filename, _, fragment = source.partition('#')
        text = (runtime / filename).read_text(encoding='utf-8')
        body = dict(section_bodies(text)).get(fragment, '') if fragment else text
        for target in required.difference(link_targets(filename, body)):
            missing.add((source, target))
    return missing


class WorkflowInstallation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / 'project'
        self.project.mkdir()
        self.core_source = self.root / 'core-source'
        shutil.copytree(CORE, self.core_source, ignore=shutil.ignore_patterns('__pycache__'))
        self.old = self.root / 'old'
        self.old.mkdir()
        for name in aek.LEGACY_REQUIRED:
            shutil.copyfile(CORE / name, self.old / name)
        (self.old / 'VERSION').write_text('0.1.1\n')

    def install_runtime(self, strategy, name=None, *, source=None):
        project = self.root / (name or strategy)
        project.mkdir()
        source = source or self.core_source
        aek.install(project, source=os.path.relpath(source, project), strategy=strategy)
        self.assertFalse((project / 'docs').exists())
        entry = (project / '.aek/ENTRY.md').read_text(encoding='utf-8')
        state = json.loads((project / '.aek/state.json').read_text(encoding='utf-8'))
        self.assertEqual(state['strategy'], strategy)
        if strategy == 'linked':
            self.assertIn('.aek/state.json', entry)
            runtime = (project / state['source']).resolve()
            self.assertEqual(runtime, source)
        else:
            self.assertIn('runtime/ENTRY.md', link_targets('ENTRY.md', entry))
            runtime = project / '.aek/runtime'
        self.assertEqual(aek.audit(project)['static_validation'], 'pass')
        return project, runtime

    def test_first_instruction_covers_joint_work_and_delegation(self):
        # A participant may see only AGENTS.md before issuing an assignment.
        # Check the visible guidance there, independently of the next page.
        (self.core_source / 'VERSION').write_bytes(b'2.0.0-0\n')
        for strategy in ('vendored', 'linked'):
            with self.subTest(strategy=strategy):
                project, _ = self.install_runtime(strategy)
                block = (project / 'AGENTS.md').read_text(encoding='utf-8')
                visible = re.sub(r'<!--.*?-->', ' ', block, flags=re.S)
                text = ' '.join(visible.split())
                # The first prerequisite must cover every project, even
                # when a later paragraph also mentions a joint task.
                prerequisite, order, work = text.partition('before')
                self.assertTrue(order, 'Missing the order of entry and product work')
                self.assertIn('.aek/ENTRY.md', prerequisite)
                self.assertRegex(prerequisite.lower(), r'\b(?:each|every|all) (?:known )?projects?\b')
                actions = work.lower().partition('.')[0]
                self.assertRegex(actions, r'\b(?:assign|delegat)\w*')
                self.assertRegex(actions, r'\bcontents?\b')
                text = text.lower()
                self.assertRegex(text, r'\b(?:each|every|all) (?:participants?|agents?|workers?)\b')
                self.assertRegex(text, r'\bowner\b[^.]*\b(?:relay|forward|pass)\w*')
                self.assertRegex(text, r'\b(?:another|other) projects?\b[^.]*\b(?:rules?|limit|restrict)\w*')
                self.assertRegex(text, r'\bsearch\w*\b[^.]*\b(?:separate|after|until)\b')
                for term in ('paths', 'metadata', 'instructions'):
                    self.assertIn(term, text)

    def test_access_request_is_visible_before_the_first_read(self):
        # A later paragraph or a hint inside the inaccessible pin cannot
        # help at the first blocked read. Inspect the installed local text.
        (self.core_source / 'VERSION').write_bytes(b'2.0.0-0\n')
        for strategy in ('vendored', 'linked'):
            project, _ = self.install_runtime(strategy)
            for name in ('AGENTS.md', '.aek/ENTRY.md'):
                with self.subTest(strategy=strategy, page=name):
                    page = (project / name).read_text(encoding='utf-8')
                    prose = re.sub(r'<!--.*?-->', '', page, flags=re.S)
                    # Check the entry's Markdown conventions. An inline
                    # command with arguments can open the pin just as
                    # early as a fenced block. Ignore single identifiers
                    # and angle-bracketed placeholders in questions.
                    before = re.split(r'```|~~~|`[^`<\s]+[ \t]+[^`\n]+`', prose, maxsplit=1)[0]
                    visible = ' '.join(before.lower().split())
                    self.assertRegex(visible, r'\b(?:ask|request)\b[^.]*\bread access\b')
                    self.assertRegex(visible, r'\b(?:file|path|directory)\b')
                    self.assertRegex(visible, r'\b(?:wait|pause|stop)\b')

    def test_vendored_entry_examples_print_complete_instructions_then_router(self):
        self.check_entry_examples('vendored')

    def test_linked_entry_examples_print_complete_instructions_then_router(self):
        self.check_entry_examples('linked')

    def check_entry_examples(self, strategy):
        for label, ending in (('LF', b'\n'), ('CRLF', b'\r\n')):
            with self.subTest(line_endings=label):
                source = shutil.copytree(self.core_source, self.root / f'pin with spaces {label}')
                (source / 'VERSION').write_bytes(b'2.0.0-0\n')
                for name in ('ENTRY.md', 'CONTRACT.md', 'ROUTES.md'):
                    path = source / name
                    path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', ending))
                project, runtime = self.install_runtime(strategy, f'project with spaces {label}', source=source)
                (project / '.aek/local.md').write_bytes(b'# Local rules\r\nKeep this decision.\r\n')
                self.check_instruction_steps(project, runtime, strategy)

    def check_instruction_steps(self, project, runtime, strategy):
        entry = (project / '.aek/ENTRY.md').read_text(encoding='utf-8')
        parts = re.split(r'^```sh\n(.*?)^```$', entry, flags=re.M | re.S)
        self.assertEqual(len(parts), 5, 'Expected two shell blocks')
        before, first, transition, second, after = parts
        local = ('.aek/local.md', '.aek/project.json', 'AGENTS.md')
        linked = strategy == 'linked'

        def prose(text):
            visible = re.sub(r'<!--.*?-->', ' ', text, flags=re.S)
            return ' '.join(visible.split())

        if linked:
            # The local-only exit, access question and wait must be visible
            # before any example opens the pin. Host enforcement is separate.
            request, question, wait = prose(before).partition('?')
            self.assertTrue(question, 'Missing linked access question before opening the pin')
            for name in ('.aek/state.json', *local):
                self.assertIn(name, request)
            request, wait = request.lower(), wait.lower()
            self.assertRegex(request, r'\bproject-local\b.*\bstop\b')
            self.assertRegex(request, r'\bask\b[^.]*\bread access\b')
            self.assertRegex(request, r'\b(?:resolved|exact) path\b[^.]*\bquestion\b')
            self.assertRegex(request, r'<(?:resolved|exact) path>[^.]*$')
            self.assertRegex(wait, r'\bwait\b[^.]*\b(?:actual|effective) access\b')
            for command in ('audit', 'overview'):
                self.assertIn(command, wait)

        # Step numbers differ across installations. The router's own
        # prerequisites must name the complete inputs for every project.
        prerequisites = prose(transition.rsplit('\n## ', 1)[-1]).lower()
        self.assertRegex(prerequisites, r'\b(?:full|complete)\b')
        self.assertRegex(prerequisites, r'\b(?:(?:each|every) project|all projects)\b')
        for requirement in ('local rules', 'pinned entry', 'authority'):
            self.assertIn(requirement, prerequisites)
        self.assertIn('procedure', prose(after).lower())

        def section(filename, title):
            # Independently locate the entire section, including the closing
            # heading printed by sed. Compare the body through its final line.
            lines = (runtime / filename).read_bytes().replace(b'\r\n', b'\n').splitlines(keepends=True)
            start = lines.index(f'## {title}\n'.encode())
            end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith(b'## '))
            return b''.join(lines[start:end + 1])

        # Run the real shell blocks, including PIN expansion and quoting. Check
        # every line in both blocks against a closed list before executing any.
        def pinned(name):
            return '"${PIN:?}/' + name + '"' if linked else '.aek/runtime/' + name

        show = 'cat ' + pinned('ENTRY.md')
        if not linked:
            show += ' ' + ' '.join(local)
        authority = "sed -n '/^## Authority and trust[[:space:]]*$/,/^## /p' " + pinned('CONTRACT.md')
        route = "sed -n '/^## Task router[[:space:]]*$/,/^## /p' "
        router = route + pinned('ROUTES.md')
        # Permit the old read-only sed variant too, so a CRLF regression
        # fails on the actual output even when sed exits successfully.
        allowed = {show, authority, router}
        allowed.update(cmd.replace('[[:space:]]*', '') for cmd in (authority, router))
        for block in (first, second):
            self.assertLessEqual(set(block.rstrip('\n').split('\n')), allowed)
        pinned_entry = (runtime / 'ENTRY.md').read_bytes()
        inline = re.findall(r'`(sed [^`\n]+ ROUTES\.md)`', pinned_entry.decode('utf-8'))
        self.assertEqual(len(inline), 1)
        self.assertIn(inline[0], {route + 'ROUTES.md', route.replace('[[:space:]]*', '') + 'ROUTES.md'})

        if os.name == 'nt':
            shell = Path(os.environ['ProgramFiles']) / 'Git/usr/bin/bash.exe'
            env = {'PATH': str(shell.parent), 'SystemRoot': os.environ['SystemRoot']}
        else:
            shell = '/bin/sh'
            env = {'PATH': os.defpath}
        if linked:
            env['PIN'] = runtime.as_posix()

        def run(script, cwd=project):
            result = subprocess.run([shell, '-s'], input=script.encode(), cwd=cwd, env=env,
                                    capture_output=True, check=True, timeout=10)
            return result.stdout.replace(b'\r\n', b'\n')

        rules = pinned_entry
        if not linked:
            rules += b''.join((project / file).read_bytes() for file in local)
        instructions = rules.replace(b'\r\n', b'\n') + section('CONTRACT.md', 'Authority and trust')
        table = section('ROUTES.md', 'Task router')
        self.assertEqual(run(first), instructions)
        self.assertEqual(run(second), table)
        self.assertEqual(run(inline[0], cwd=runtime), table)

        # A heading alone and a skipped file still yield successful commands.
        # Also reject all the right text returned in the wrong step.
        if not linked:
            self.assertNotEqual(run(first.replace(' .aek/local.md', '')), instructions)
        self.assertNotEqual(run(first.replace(',/^## /p', 'p')), instructions)
        self.assertNotEqual(run(second.replace(',/^## /p', 'p')), table)
        self.assertNotEqual(run(first + second), instructions)

    def test_routing_links_resolve_within_the_installed_pin(self):
        for strategy in ('vendored', 'linked'):
            with self.subTest(strategy=strategy):
                _, runtime = self.install_runtime(strategy)
                self.assertEqual(missing_transitions(runtime), set())
                pages = {p.name: p.read_text(encoding='utf-8') for p in runtime.glob('*.md')}
                anchors = {name: [key for key, _ in section_bodies(text)] for name, text in pages.items()}
                for name, text in pages.items():
                    for link in link_targets(name, text):
                        filename, _, fragment = link.partition('#')
                        target = (runtime / filename).resolve()
                        self.assertEqual(target.parent, runtime, link)
                        self.assertTrue(target.is_file(), link)
                        if fragment:
                            self.assertEqual(anchors[target.name].count(fragment), 1, link)

                routes = dict(section_bodies(pages['ROUTES.md']))
                # A standalone reviewer may never visit the implementation
                # procedure, even if it links to the same evidence rules.
                review_rows = [row for row in routes['task-router'].splitlines()
                               if row.startswith('|') and re.search(r'\breview\b', row.split('|')[1], re.I)
                               and 'feedback' not in row.split('|')[1].lower()]
                self.assertEqual(len(review_rows), 1)
                self.assertIn('CONTRACT.md#verification-review-and-evidence',
                              set(link_targets('ROUTES.md', review_rows[0])))

                named = routes['named-skills']
                for skill, route in (
                    ('aek-spec', 'specification-interview'),
                    ('aek-feature', 'feature-in-two-phases'),
                    ('aek-small-change', 'direct-work-and-small-change'),
                    ('aek-bugfix', 'bugfix-with-red-test'),
                ):
                    rows = [line for line in named.splitlines() if line.startswith('|') and f'`{skill}`' in line]
                    self.assertEqual(len(rows), 1, skill)
                    self.assertEqual(next(link_targets('ROUTES.md', rows[0]), None), 'ROUTES.md#' + route, skill)

    def test_missing_transition_is_detected_even_if_link_exists_elsewhere(self):
        for strategy in ('vendored', 'linked'):
            _, runtime = self.install_runtime(strategy)
            self.assertEqual(missing_transitions(runtime), set(), strategy)
            cases = (
                (ROUTER, CHANGES), (ROUTER, DISCOVERY), (DIRECT, CONSENT), (BUGFIX, CONSENT),
                (TWO_PHASE, INTERVIEW), (TWO_PHASE, GATE), (TWO_PHASE, PLAN),
                (WORKED_INTERVIEW, EXAMPLE), (WORKED_PLAN, EXAMPLE),
            )
            for index, (source, target) in enumerate(cases):
                with self.subTest(strategy=strategy, source=source, target=target):
                    filename, anchor = source.split('#')
                    copy = self.root / f'broken-{strategy}-{index}'
                    shutil.copytree(runtime, copy)
                    page = copy / filename
                    text = page.read_text(encoding='utf-8')
                    body = dict(section_bodies(text))[anchor]
                    # Preserve the destination and a valid reference elsewhere.
                    redirected = body.replace(f'({target})', '(ENTRY.md)')
                    redirected += f'\n`[Old link]({target})`\n'
                    broken = text.replace(body, redirected, 1) + f'\n## Elsewhere\n[Reference]({target})\n'
                    page.write_text(broken, encoding='utf-8')
                    self.assertIn(target, link_targets(filename, broken))
                    self.assertEqual(missing_transitions(copy), {(source, target)})

    def test_installed_template_and_example(self):
        headings = [
            '1. Goal and scope', '2. Current behavior', '3. Required behavior',
            '4. Contracts and constraints', '5. Impact and risks',
            '6. Acceptance criteria', '7. Decisions and open questions',
        ]
        for strategy in ('vendored', 'linked'):
            _, runtime = self.install_runtime(strategy)
            for name in ('SPEC_TEMPLATE.md', EXAMPLE):
                with self.subTest(strategy=strategy, document=name):
                    text = (runtime / name).read_text(encoding='utf-8')
                    parts = re.split(r'^## +(.+)$', text, flags=re.MULTILINE)
                    self.assertEqual(parts[1::2], headings)
                    metadata = dict(re.findall(r'^\| *([^|\n]+?) *\| *([^|\n]+?) *\| *$',
                                               parts[0], re.MULTILINE))
                    self.assertEqual(metadata.get('Template version'), '1')
                    for field in ('Specification version and date', 'Status', 'Readers', 'Sources'):
                        self.assertTrue(metadata.get(field, '').strip(), field)

                    sections = dict(zip(headings, parts[2::2]))
                    behavior = sections['3. Required behavior']
                    criteria = sections['6. Acceptance criteria']
                    self.assertTrue(behavior.partition('### ')[0].strip(), 'Missing solution overview')
                    ids = re.findall(r'^### +(R\d+)$', behavior, re.MULTILINE)
                    self.assertTrue(ids)
                    self.assertEqual(len(ids), len(set(ids)))
                    checks = re.findall(r'\[(R\d+)\]\(#(r\d+)\)', criteria)
                    self.assertEqual(set(checks), {(key, key.lower()) for key in ids})

    def test_worked_export_can_be_checked_from_either_document(self):
        # Derive the two oracle streams independently of both documents.
        # Checking only equality between the examples would accept a shared
        # omission or an accidental sort in both.
        batches = {'Pair': [('A101', 2), ('A102', 5)],
                   'Triple': [('A102', 5), ('A101', 2), ('A103', 3)]}
        expected = [(label, r'order_id\tquantity\n' + ''.join(
            rf'{order}\t{quantity}\n' for order, quantity in batch)) for label, batch in batches.items()]
        for strategy in ('vendored', 'linked'):
            _, runtime = self.install_runtime(strategy)
            spec_text = (runtime / EXAMPLE).read_text(encoding='utf-8')
            workflow = (runtime / 'WORKFLOW.md').read_text(encoding='utf-8')
            spec_checks = spec_text.partition('## 6. Acceptance criteria\n')[2].partition('\n## ')[0]
            worked_plan = workflow.partition('## Worked plan\n')[2].partition('\n## ')[0]
            for name, body in ((EXAMPLE, spec_checks), (WORKED_PLAN, worked_plan)):
                with self.subTest(strategy=strategy, section=name):
                    visible = re.sub(r'<!--.*?-->', '', body, flags=re.S)
                    outputs = re.findall(r'^\| *(\w+) *\| *`(order_id\\tquantity\\n[^`\n]+)` *\| *$',
                                         visible, flags=re.M)
                    self.assertCountEqual(outputs, expected)
                    self.assertEqual(visible.count(r'order_id\tquantity\n'), len(expected))

    def test_legacy_upgrade_adds_workflow_and_preserves_local_decisions(self):
        aek.install(self.project, source='../old')
        local = self.project / '.aek/local.md'
        local.write_text('Owner decisions retained\n')
        routes = self.project / '.aek/runtime/ROUTES.md'
        routes.write_bytes(routes.read_bytes() + b'\nOwner route adaptation\n')
        expected = routes.read_bytes()
        # ROUTES upstream has no change; the local edit is non-overlapping.
        incoming = self.root / 'new'
        shutil.copytree(CORE, incoming, ignore=shutil.ignore_patterns('__pycache__'))
        result = aek.upgrade(self.project, source='../new', allow_major=True)
        self.assertEqual(result['kit_version'], (CORE / 'VERSION').read_text().strip())
        self.assertEqual(routes.read_bytes(), expected)
        self.assertEqual(local.read_text(), 'Owner decisions retained\n')
        self.assertTrue((self.project / '.aek/runtime/workflow.py').is_file())
        self.assertEqual(aek.audit(self.project)['static_validation'], 'fail')
        run = subprocess.run([sys.executable, '-B', str(self.project / '.aek/runtime/aek.py'),
                              'work', 'template', 'task'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)['kind'], 'task')

    def test_current_verifier_restores_exact_seven_file_legacy_pin(self):
        agents = self.project / 'AGENTS.md'
        owner = b'# Original rules\r\n'
        agents.write_bytes(owner)
        aek.install(self.project, source='../old')
        installed_agents = owner + aek.LEGACY_BLOCK
        self.assertEqual(agents.read_bytes(), installed_agents)
        state = (self.project / '.aek/state.json').read_bytes()
        (self.project / '.aek/runtime/ENTRY.md').unlink()
        result = aek.restore(self.project, source='../old')
        self.assertEqual(result['changed'], ['ENTRY.md'])
        self.assertEqual(agents.read_bytes(), installed_agents)
        self.assertEqual((self.project / '.aek/state.json').read_bytes(), state)
        self.assertEqual(aek.audit(self.project)['static_validation'], 'pass')
        self.assertFalse((self.project / '.aek/runtime/workflow.py').exists())
        aek.uninstall(self.project)
        self.assertEqual(agents.read_bytes(), owner)

    def test_dispatch_uses_installed_sibling_and_missing_helper_is_error(self):
        aek.install(self.project)
        runtime = self.project / '.aek/runtime'
        (self.project / 'workflow.py').write_text('raise RuntimeError("CWD shadow")\n')
        command = [sys.executable, '-B', str(runtime / 'aek.py'), 'work', 'template', 'run']
        run = subprocess.run(command, cwd=self.project, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertFalse(json.loads(run.stdout)['live'])
        (runtime / 'workflow.py').unlink()
        run = subprocess.run(command, cwd=self.project, capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(json.loads(run.stdout)['status'], 'error')

    def test_installed_feature_gate(self):
        for strategy in ('vendored', 'linked'):
            with self.subTest(strategy=strategy):
                project, runtime = self.install_runtime(strategy)
                document = project / 'spec.md'
                document.write_text('# Approved outcome\n', encoding='utf-8')
                command = [sys.executable, '-B', str(runtime / 'aek.py'), 'work', 'gate',
                           'plan', '--spec', document.name]
                run = subprocess.run(command, cwd=project, capture_output=True, text=True)
                blocked = json.loads(run.stdout)
                self.assertEqual((run.returncode, blocked['status']), (1, 'awaiting_spec_approval'))
                run = subprocess.run(command + ['--approved-spec', blocked['spec_id']], cwd=project,
                                     capture_output=True, text=True)
                self.assertEqual((run.returncode, json.loads(run.stdout)['status']), (0, 'ready_to_plan'))

    def test_installed_next_help_example(self):
        # A missing, nonportable or incorrect example must fail on its actual
        # generated records, not merely on the words printed by --help.
        for strategy in ('vendored', 'linked', 'standalone'):
            with self.subTest(strategy=strategy):
                consumer = self.root / ('help-' + strategy)
                consumer.mkdir()
                if strategy == 'standalone':
                    skills = consumer / 'skills'
                    installed = subprocess.run(
                        [sys.executable, '-B', str(CORE.parents[2] / 'scripts/install_skill.py'),
                         '--skills-dir', str(skills)], capture_output=True, text=True)
                    self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
                    helper = skills / 'agent-engineering-kit/core/aek.py'
                else:
                    aek.install(consumer, source='../core-source', strategy=strategy)
                    helper = (consumer / '.aek/runtime/aek.py' if strategy == 'vendored'
                              else self.core_source / 'aek.py')
                example_dir = consumer / 'example'
                example_dir.mkdir()
                command = [sys.executable, '-B', str(helper), 'work']
                before = {p.relative_to(consumer): p.read_bytes()
                          for p in consumer.rglob('*') if p.is_file()}
                help_run = subprocess.run(command + ['next', '--help'], cwd=consumer,
                                          capture_output=True, text=True)
                self.assertEqual(help_run.returncode, 0, help_run.stderr)
                self.assertEqual(before, {p.relative_to(consumer): p.read_bytes()
                                         for p in consumer.rglob('*') if p.is_file()})
                blocks = re.findall(r'^```python\n(.*?)^```$', help_run.stdout, re.M | re.S)
                self.assertEqual(len(blocks), 1, 'Installed next help needs one executable Python example')
                self.assertFalse((consumer / 'docs').exists())
                example = subprocess.run(
                    [sys.executable, '-B', '-c', blocks[0], str(helper), str(example_dir)],
                    cwd=consumer, capture_output=True, text=True)
                self.assertEqual(example.returncode, 0, example.stdout + example.stderr)
                shown = json.loads(example.stdout)
                task = json.loads((example_dir / 'task.json').read_text())
                history = json.loads((example_dir / 'history.json').read_text())
                self.assertEqual(task['budgets']['seconds'], 30)
                self.assertGreater(task['budgets']['attempts'], 2)
                self.assertEqual(len(history), 2)
                self.assertEqual(len({a['id'] for a in history}), 2)
                task_digest = hashlib.sha256(json.dumps(
                    task, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
                previous = None
                for index, (attempt, seconds, tokens, calls) in enumerate(
                        zip(history, (10, 7), (100, 70), (2, 1)), 1):
                    self.assertEqual((attempt['task_id'], attempt['task_digest']),
                                     (task['id'], task_digest))
                    self.assertEqual((attempt['sequence'], attempt['previous_attempt_digest']),
                                     (index, previous))
                    self.assertEqual(attempt['usage'], {'seconds': seconds, 'tokens': tokens,
                                                       'tool_calls': calls, 'cost': None})
                    self.assertTrue(all(c['status'] == 'unknown' and c['executed'] == 0
                                        and c['evidence'] == [] for c in attempt['checks']))
                    self.assertIsNone(attempt['review'])
                    previous = hashlib.sha256(json.dumps(
                        attempt, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
                repeated = subprocess.run(command + ['next', '--task', str(example_dir / 'task.json'),
                                            '--history', str(example_dir / 'history.json')],
                                           cwd=consumer, capture_output=True, text=True)
                self.assertEqual(repeated.returncode, 0, repeated.stdout + repeated.stderr)
                actual = json.loads(repeated.stdout)
                self.assertEqual(shown, actual)
                self.assertEqual((actual['action'], actual['attempts']), ('continue', 2))
                self.assertEqual(actual['usage'], {'seconds': 17, 'tokens': 170,
                                                  'tool_calls': 3, 'cost': None})

    def test_cli_restore_executes_source_despite_stale_unchecked_bytecode(self):
        aek.install(self.project)
        runtime = self.project / '.aek/runtime'
        workflow = runtime / 'workflow.py'
        cache_prefix = self.root / 'pycache-prefix'
        env = dict(os.environ, PYTHONPYCACHEPREFIX=str(cache_prefix))
        cache_path = subprocess.run(
            [sys.executable, '-c',
             'import importlib.util, sys; print(importlib.util.cache_from_source(sys.argv[1]))',
             str(workflow)], capture_output=True, text=True, env=env)
        self.assertEqual(cache_path.returncode, 0, cache_path.stderr)
        cache = Path(cache_path.stdout.strip())
        cache.parent.mkdir(parents=True, exist_ok=True)
        evil = self.root / 'evil.py'
        evil.write_text('def main(argv=None):\n print("CACHED-AUDIT-CANARY")\n return 0\n')
        py_compile.compile(str(evil), cfile=str(cache), dfile=str(workflow),
                           invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
        cached_canary = cache.read_bytes()
        workflow.write_text('# divergent bytes to be repaired\n')
        source = os.path.relpath(self.core_source, self.project)
        command = [sys.executable, '-B', str(runtime / 'aek.py'), 'restore', str(self.project),
                   '--source', source, '--replace', 'workflow.py']
        restored = subprocess.run(command, capture_output=True, text=True, env=env)
        self.assertEqual(restored.returncode, 0, restored.stdout + restored.stderr)
        self.assertEqual(json.loads(restored.stdout)['static_validation'], 'pass')
        self.assertEqual(cache.read_bytes(), cached_canary)
        run = subprocess.run([sys.executable, '-B', str(runtime / 'aek.py'), 'work', 'template', 'task'],
                             cwd=self.project, capture_output=True, text=True, env=env)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn('CACHED-AUDIT-CANARY', run.stdout)
        self.assertEqual(cache.read_bytes(), cached_canary)
        self.assertEqual(json.loads(run.stdout)['kind'], 'task')

    def test_cli_install_rejects_unsupported_nested_source_without_writes(self):
        (self.old / 'assets').mkdir()
        (self.old / 'assets/schema.json').write_text('{}\n')
        command = [sys.executable, str(CORE / 'aek.py'), 'install', str(self.project),
                   '--source', '../old']
        run = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn('unsupported resource', json.loads(run.stdout)['error'])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_new_version_requires_both_workflow_resources(self):
        incoming = self.root / 'new'
        shutil.copytree(CORE, incoming, ignore=shutil.ignore_patterns('__pycache__'))
        cache = incoming / '__pycache__' / 'workflow.pyc'
        cache.parent.mkdir()
        cache.write_bytes(b'ignored interpreter cache')
        self.assertIn('workflow.py', aek.bundle(incoming)[1])
        for name in ('workflow.py', 'WORKFLOW.md'):
            data = (incoming / name).read_bytes()
            (incoming / name).unlink()
            with self.assertRaises(aek.Conflict):
                aek.bundle(incoming)
            (incoming / name).write_bytes(data)

    def test_maintenance_manual_required_only_from_its_introduction(self):
        manual = self.core_source / 'MAINTENANCE.md'
        original = manual.read_bytes()
        manual.unlink()
        version = self.core_source / 'VERSION'
        version.write_text('0.4.4-rc.5\n')
        with self.assertRaises(aek.Conflict):
            aek.install(self.project, source='../core-source')
        self.assertEqual(list(self.project.iterdir()), [])
        version.write_text('0.4.4-rc.4\n')
        aek.install(self.project, source='../core-source')
        self.assertEqual(aek.audit(self.project)['static_validation'], 'pass')
        manual.write_bytes(original)
        version.write_text('0.4.4-rc.5\n')
        aek.upgrade(self.project, source='../core-source')
        self.assertEqual((self.project / '.aek/runtime/MAINTENANCE.md').read_bytes(), original)
        self.assertEqual(aek.audit(self.project)['static_validation'], 'pass')

    def test_spec_resources_across_pin_lifecycle(self):
        resources = ('SPEC_TEMPLATE.md', 'SPEC_EXAMPLE.md')
        old = self.root / 'stable-core'
        shutil.copytree(self.core_source, old)
        (old / 'VERSION').write_text('0.4.5\n')
        for name in resources:
            (old / name).unlink()
        for strategy in ('vendored', 'linked'):
            for name in resources:
                with self.subTest(strategy=strategy, resource=name):
                    project = self.root / (strategy + name)
                    project.mkdir()
                    source = self.root / ('source-' + strategy + name)
                    shutil.copytree(self.core_source, source)
                    relative_source = '../' + source.name
                    resource = source / name
                    saved = resource.read_bytes()
                    resource.unlink()
                    with self.assertRaisesRegex(aek.Conflict, 'KIT source is incomplete'):
                        aek.install(project, source=relative_source, strategy=strategy)
                    self.assertEqual(list(project.iterdir()), [])
                    aek.install(project, source='../stable-core', strategy=strategy)
                    with self.assertRaisesRegex(aek.Conflict, 'KIT source is incomplete'):
                        aek.upgrade(project, source=relative_source, allow_major=True)
                    self.assertEqual(aek.audit(project)['static_validation'], 'pass')
                    resource.write_bytes(saved)
                    aek.upgrade(project, source=relative_source, allow_major=True)
                    incomplete = self.root / ('incomplete-' + strategy + name)
                    shutil.copytree(source, incomplete)
                    (incomplete / name).unlink()
                    with self.assertRaisesRegex(aek.Conflict, 'KIT source is incomplete'):
                        aek.restore(project, source='../' + incomplete.name,
                                    allow_linked_write=(strategy == 'linked'))
                    runtime = project / '.aek/runtime' if strategy == 'vendored' else source
                    (runtime / name).unlink()
                    self.assertEqual(aek.audit(project)['static_validation'], 'fail')
                    if strategy == 'vendored':
                        aek.restore(project, source=relative_source)
                    else:
                        (incomplete / name).write_bytes(saved)
                        aek.restore(project, source='../' + incomplete.name, allow_linked_write=True)
                    self.assertEqual((runtime / name).read_bytes(), saved)
                    self.assertEqual(aek.audit(project)['static_validation'], 'pass')

    def test_stable_requires_documentation_and_upgrades_nine_file_candidate(self):
        incoming = self.core_source
        (incoming / 'VERSION').write_text('0.4.0\n')
        documentation = (incoming / 'DOCUMENTATION.md').read_bytes()
        (incoming / 'DOCUMENTATION.md').unlink()
        with self.assertRaises(aek.Conflict):
            aek.install(self.project, source='../core-source')
        self.assertEqual(list(self.project.iterdir()), [])

        # Historical candidate pins had nine files and must remain usable.
        (incoming / 'VERSION').write_text('0.4.0-rc.1\n')
        aek.install(self.project, source='../core-source')
        self.assertEqual(aek.audit(self.project)['static_validation'], 'pass')
        self.assertFalse((self.project / '.aek/runtime/DOCUMENTATION.md').exists())
        (self.project / '.aek/runtime/ROUTES.md').unlink()
        aek.restore(self.project, source='../core-source')
        self.assertFalse((self.project / '.aek/runtime/DOCUMENTATION.md').exists())

        (incoming / 'VERSION').write_text('0.4.0\n')
        (incoming / 'DOCUMENTATION.md').write_bytes(documentation)
        aek.upgrade(self.project, source='../core-source')
        self.assertEqual((self.project / '.aek/runtime/DOCUMENTATION.md').read_bytes(), documentation)
        self.assertEqual(aek.audit(self.project)['static_validation'], 'pass')
        self.assertEqual(aek.upgrade(self.project, source='../core-source')['status'], 'unchanged')


if __name__ == '__main__':
    unittest.main()
