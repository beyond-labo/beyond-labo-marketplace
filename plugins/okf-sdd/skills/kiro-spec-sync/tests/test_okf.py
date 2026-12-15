"""Black-box tests. Requires the pinned Lean toolchain, including for negative proof tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
CLI = SKILL / 'scripts/okf.py'


def files(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*') if p.is_file()}


class CheckerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.feature = self.root / '.kiro/specs/demo'
        self.state = self.feature / 'spec.json'
        self.cli('init', '--example', 'coverage')

    def cli(self, command, *flags, feature='demo', ok=True, stdin='', env=None):
        args = [sys.executable, str(CLI), command, '--root', str(self.root), *flags]
        if feature:
            args.extend(['--feature', feature])
        proc = subprocess.run(args, capture_output=True, text=True, input=stdin, env=env)
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def update(self, **fields):
        s = json.loads(self.state.read_text())
        s.update(fields)
        self.state.write_text(json.dumps(s))

    def test_readonly_check_and_approval_boundary(self):
        before = files(self.root)
        self.cli('check')
        self.cli('gate', ok=False)
        self.cli('snapshot', ok=False)
        self.assertEqual(before, files(self.root))
        self.cli('snapshot', '--reviewed')
        data = json.loads(self.state.read_text())
        self.assertFalse(any(a['approved'] for a in data['approvals'].values()))
        self.assertFalse(data['ready_for_implementation'])
        self.assertEqual(len(data['freshness']['checked_inputs']), 3)
        for stage in data['approvals'].values():
            stage['approved'] = True
        data['freshness']['status'] = 'current'
        self.update(**data)
        self.cli('gate', ok=False)
        self.update(ready_for_implementation=True)
        self.cli('gate')
        plan = self.feature / 'Tasks.lean'
        plan.write_text(plan.read_text() + '\n--! extra explanation\n')
        self.cli('render')
        old = self.state.read_bytes()
        self.assertIn('NEEDS_REVIEW', str(self.cli('gate', ok=False)))
        self.assertEqual(old, self.state.read_bytes())

    def test_new_spec_cannot_pass_and_init_does_not_overwrite(self):
        self.cli('init', feature='new')
        before = files(self.root)
        self.cli('init', ok=False)
        for command in ('check', 'gate'):
            self.cli(command, feature='new', ok=False)
        self.cli('snapshot', '--reviewed', feature='new', ok=False)
        self.assertEqual(before, files(self.root))

    def test_partial_stages_compile_in_order(self):
        data = json.loads(self.state.read_text())
        for module, stage in [('Tasks', 'tasks'), ('Design', 'design')]:
            for ext in ('.lean', '.mdx'):
                (self.feature / (module + ext)).unlink()
            data['approvals'][stage]['generated'] = False
        data['phase'] = 'requirements-generated'
        self.update(**data)
        self.cli('check')
        self.cli('oracle', stdin='{"input":{},"output":true}', ok=False)
        data['approvals']['design']['approved'] = True
        self.update(**data)
        self.cli('check', ok=False)

    def test_mdx_is_deterministic_escaped_and_never_authoritative(self):
        source = self.feature / 'Spec.lean'
        source.write_text(source.read_text() + '\n--! {danger} <script> ~~~~\n')
        self.cli('index', feature=None)
        before = files(self.root)
        self.cli('index', feature=None)
        self.assertEqual(before, files(self.root))
        doc = source.with_suffix('.mdx')
        self.assertIn('&#123;danger&#125; &lt;script&gt;', doc.read_text())
        doc.write_text(doc.read_text() + 'false claim\n')
        self.assertIn('MDX_DRIFT', str(self.cli('check', ok=False)))
        self.cli('snapshot', '--reviewed', ok=False)
        self.cli('render')
        self.assertEqual(before, files(self.root))
        doc.write_text('handmade\n')
        self.cli('render', ok=False)
        self.assertEqual(doc.read_text(), 'handmade\n')
        self.update(depends_on=['.kiro/specs/demo/Spec.mdx'])
        doc.write_bytes(before['.kiro/specs/demo/Spec.mdx'])
        self.cli('check', ok=False)

    def test_legacy_detected_and_unrelated_feature_isolated(self):
        old = self.feature.parent / 'old'
        old.mkdir()
        (old / 'requirements.md').write_text('# keep')
        (old / 'spec.json').write_text('{"ready_for_implementation":true}')
        before = files(self.root)
        self.assertIn('MIGRATION_REQUIRED', str(self.cli('check', feature=None, ok=False)))
        for command in ('init', 'render', 'gate'):
            self.cli(command, feature='old', ok=False)
        self.cli('check')
        self.assertEqual(before, files(self.root))

    def test_symlink_and_escaping_inputs(self):
        for name in ['../bad', 'foo/bar', '.', 'Bad']:
            self.cli('init', feature=name, ok=False)
        for dep in ['../outside', 'missing', str(self.state)]:
            self.update(depends_on=[dep])
            self.cli('snapshot', '--reviewed', ok=False)
        doc = self.feature / 'Spec.mdx'
        doc.unlink()
        doc.symlink_to(self.state)
        old = self.state.read_bytes()
        self.cli('render', ok=False)
        self.assertEqual(self.state.read_bytes(), old)

    def test_lean_required(self):
        result = self.cli('check', ok=False, env=dict(os.environ, PATH=''))
        self.assertIn('lean', str(result))

    def test_proof_holes_shortcuts_and_wrong_statements(self):
        source = self.feature / 'Spec.lean'
        original = source.read_text()
        for shortcut in ('sorry', 'admit', 'axiom invalid : False', 'native_decide'):
            source.write_text(original + '\n' + shortcut)
            self.cli('render')
            self.assertIn('unsupported', str(self.cli('check', ok=False)))
        source.write_text(original.split('theorem spec_total')[0] + 'theorem spec_total : True := by trivial\n')
        self.cli('render')
        self.assertIn('Audit.lean', str(self.cli('snapshot', '--reviewed', ok=False)))

    def test_missing_requirement_rejected_even_if_tasks_cover_remaining_ids(self):
        source = self.feature / 'Spec.lean'
        source.write_text(source.read_text().replace('["1.1", "1.2"]', '["1.1"]'))
        self.cli('render')
        self.assertIn('Spec.lean', str(self.cli('check', ok=False)))

    def test_broken_equivalence(self):
        design = self.feature / 'Design.lean'
        design.write_text(design.read_text().replace('o == (', 'o != ('))
        self.cli('render')
        self.assertIn('Design.lean', str(self.cli('check', ok=False)))

    def test_oracle_reports_line_number_and_malformed_inputs_fail(self):
        rows = (SKILL / 'assets/examples/coverage/cases.jsonl').read_text()
        result = self.cli('oracle', stdin=rows)
        self.assertEqual((result['cases'], result['failed_lines']), (3, []))
        self.assertEqual(self.cli('oracle', stdin=rows.replace('false', 'true'), ok=False)['failed_lines'], [2, 3])
        for bad in ('', '{}', 'not JSON', '{"input":1,"input":2,"output":false}',
                    '{"input":{"requested":[],"accepted":[]},"output":"false"}'):
            self.cli('oracle', stdin=bad, ok=False)

    def test_design_must_be_executable(self):
        (self.feature / 'Design.lean').write_text("""import Spec
open Classical
noncomputable def checkSpec (i : Input) (o : Output) : Bool :=
  if Spec i o then true else false

theorem checkSpec_iff (i : Input) (o : Output) :
    checkSpec i o = true ↔ Spec i o := by
  simp [checkSpec]
""")
        self.cli('render')
        self.assertIn('Runner.lean', str(self.cli('check', ok=False)))

    def test_brief_to_feature_and_index_drift(self):
        other = self.feature.parent / 'new'
        other.mkdir()
        (other / 'Brief.lean').write_text('def candidate := 1')
        self.cli('index', feature=None)
        self.cli('check', feature='new')
        self.cli('init', '--example', 'coverage', feature='new')
        self.cli('check', feature='new')
        index = other.parent / 'index.mdx'
        index.write_text('broken')
        self.assertIn('MDX_DRIFT', str(self.cli('check', feature=None, ok=False)))

    def test_task_coverage_order_and_progress(self):
        source = self.feature / 'Tasks.lean'
        original = source.read_text()
        for change in (original.replace('["1"],', '["2"],'), original.replace(', "1.2"', '')):
            source.write_text(change)
            self.cli('render')
            self.cli('check', ok=False)
        source.write_text(original)
        self.update(completed_tasks=['2'])
        self.cli('render')
        self.cli('check', ok=False)

    def test_transitive_dependencies_and_cycles(self):
        shared = self.root / '.kiro/steering'
        shared.mkdir()
        rule = shared / 'Policy.lean'
        rule.write_text('def limit : Nat := 12\n')
        self.cli('init', '--example', 'coverage', feature='consumer')
        consumer = self.feature.parent / 'consumer/spec.json'
        s = json.loads(consumer.read_text())
        s['depends_on'] = ['.kiro/specs/demo/Spec.lean']
        consumer.write_text(json.dumps(s))
        self.update(depends_on=['.kiro/specs/consumer/Spec.lean'])
        self.assertIn('cyclic', str(self.cli('check', ok=False)))
        self.update(depends_on=['.kiro/steering/Policy.lean'])
        self.cli('render', feature=None)
        self.cli('snapshot', '--reviewed')
        fresh = json.loads(self.state.read_text())['freshness']
        fresh['status'] = 'current'
        self.update(freshness=fresh)
        self.cli('snapshot', '--reviewed', feature='consumer')
        self.assertIn('.kiro/steering/Policy.lean', json.loads(consumer.read_text())['freshness']['checked_inputs'])
        data = json.loads(consumer.read_text())
        for flags in data['approvals'].values():
            flags['approved'] = True
        data['freshness']['status'] = 'current'
        data['ready_for_implementation'] = True
        consumer.write_text(json.dumps(data))
        self.assertIn('upstream approval', str(self.cli('gate', feature='consumer', ok=False)))
        rule.write_text('def limit : Nat := 11\n')
        self.cli('render', feature=None)
        self.assertIn('NEEDS_REVIEW', str(self.cli('check', feature='consumer', ok=False)))


if __name__ == '__main__':
    unittest.main()
