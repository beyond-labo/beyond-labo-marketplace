"""Black-box tests. Requires the pinned Lean toolchain, including for negative proof tests."""
import hashlib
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

    def approve(self, *stages, feature='demo'):
        for stage in stages or ('requirements', 'design', 'tasks'):
            self.cli('approve', '--stage', stage, feature=feature)

    def ready(self):
        self.cli('snapshot', '--reviewed')
        self.approve()
        data = json.loads(self.state.read_text())
        data['freshness']['status'] = 'current'
        self.update(**{**data, 'ready_for_implementation': True})

    def test_design_cannot_supply_its_own_contract(self):
        design = self.feature / 'Design.lean'
        design.write_text("""import Lean
abbrev Input := Lean.Json
abbrev Output := Bool
def Spec (_ : Input) (_ : Output) : Prop := True
def checkSpec (_ : Input) (_ : Output) : Bool := true
theorem checkSpec_iff (i : Input) (o : Output) : checkSpec i o = true ↔ Spec i o := by
  simp [checkSpec, Spec]
""")
        self.cli('render')
        row = '{"input":{"accepted":[1],"requested":[1,2]},"output":true}'
        for command in ('check', 'oracle'):
            result = self.cli(command, stdin=row, ok=False)
            self.assertIn('already contains', str(result))

    def test_literal_lines_are_neither_notes_nor_approval_exempt(self):
        spec = self.feature / 'Spec.lean'
        design = self.feature / 'Design.lean'
        spec.write_text('''import Lean
--! real explanation
abbrev Input := String
abbrev Output := Bool
def tag := r"begin
--!allow
end"
def requirements : List String := ["1.1", "1.2"]
def Spec (i : Input) (o : Output) : Prop := o = decide (i = tag)
def Requirement (_ : String) := Spec
def Invariant := Spec
theorem spec_iff_requirements (i : Input) (o : Output) :
    Spec i o ↔ ∀ id ∈ requirements, Requirement id i o := by
  simp [Requirement, requirements]
theorem spec_safe (i : Input) (o : Output) : Spec i o → Invariant i o := id
theorem spec_total (i : Input) : ∃ o, Spec i o := ⟨_, rfl⟩
theorem requirements_nontrivial : ∀ id ∈ requirements, ∃ i o, ¬ Requirement id i o :=
  fun _ _ => ⟨tag, false, by simp [Requirement, Spec]⟩
theorem invariant_nontrivial : ∃ i o, ¬ Invariant i o :=
  ⟨tag, false, by simp [Invariant, Spec]⟩
''')
        design.write_text("""import Spec
def checkSpec (i : Input) (o : Output) : Bool := decide (o = decide (i = tag))
theorem checkSpec_iff (i : Input) (o : Output) : checkSpec i o = true ↔ Spec i o := by
  simp [checkSpec, Spec]
""")
        self.cli('render')
        mdx = spec.with_suffix('.mdx').read_text()
        self.assertIn('<p>real explanation</p>', mdx)
        self.assertNotIn('<p>allow</p>', mdx)
        self.ready()
        self.cli('oracle', stdin=json.dumps(dict(input="begin\n--!allow\nend", output=True)))
        before = self.state.read_bytes()
        original = spec.read_text()
        for change in ('--!deny', '--!allow\n'):
            spec.write_text(original.replace('--!allow', change))
            self.cli('render')
            self.assertIn('STALE_APPROVAL', str(self.cli('snapshot', '--reviewed', ok=False)))
            self.cli('gate', ok=False)
            self.assertEqual(before, self.state.read_bytes())

    def test_completion_requires_fresh_replayable_evidence(self):
        implementation = self.root / 'example.py'
        implementation.write_text('def allowed(a, r): return bool(r) and set(r) <= set(a)\n')
        cases = self.root / 'observed.jsonl'
        bad = '{"input":{"accepted":[1],"requested":[1,2]},"output":true}'
        cases.write_text(bad)
        flags = ['--implementation', implementation.name, '--cases', cases.name]
        self.assertIn('NOT_READY', str(self.cli('complete', '--task', '1', *flags, ok=False)))
        self.ready()
        state = self.state.read_bytes()
        self.assertEqual(self.cli('oracle', stdin=bad, ok=False)['failed_lines'], [1])
        self.update(completed_tasks=['1', '2'])
        for command in ('check', 'gate'):
            self.assertIn('UNVERIFIED_TASKS', str(self.cli(command, ok=False)))
        self.state.write_bytes(state)
        failed = self.cli('complete', '--task', '1', *flags, ok=False)
        self.assertIn('ORACLE_FAILED: task 1, line 1', str(failed))
        self.assertEqual(state, self.state.read_bytes())

        cases.write_text(bad.replace('true', 'false'))
        self.assertIn('unfinished prerequisites', str(self.cli('complete', '--task', '2', *flags, ok=False)))
        self.assertEqual(state, self.state.read_bytes())
        self.assertEqual(self.cli('complete', '--task', '1', *flags)['verified_tasks'], ['1'])
        self.assertEqual(self.cli('oracle', stdin=bad, ok=False)['failed_lines'], [1])
        self.assertEqual(self.cli('complete', '--task', '2', *flags)['verified_tasks'], ['1', '2'])
        saved = self.state.read_bytes()
        self.assertEqual(self.cli('gate')['verified_tasks'], ['1', '2'])
        self.assertEqual(self.cli('check')['verified_tasks'], ['1', '2'])
        # Removing only the prerequisite must not silently revalidate the dependent task.
        dependent = json.loads(saved)['completion_evidence']['2']
        self.update(completed_tasks=['2'], completion_evidence={'2': dependent})
        self.assertIn('STALE_EVIDENCE', str(self.cli('complete', '--task', '1', *flags, ok=False)))
        self.state.write_bytes(saved)
        old = implementation.read_bytes()
        implementation.write_text('def allowed(a, r): return True\n')
        self.assertIn('STALE_EVIDENCE', str(self.cli('gate', ok=False)))
        self.assertIn('STALE_EVIDENCE', str(self.cli('snapshot', '--reviewed', ok=False)))
        implementation.write_bytes(old)
        cases.write_text(bad)
        self.assertIn('STALE_EVIDENCE', str(self.cli('check', ok=False)))
        self.assertEqual(saved, self.state.read_bytes())
        # A hand-edited digest cannot make a failing observation pass.
        data = json.loads(saved)
        for record in data['completion_evidence'].values():
            record['cases_sha256'] = hashlib.sha256(cases.read_bytes()).hexdigest()
        self.update(**data)
        self.assertIn('ORACLE_FAILED', str(self.cli('gate', ok=False)))

    def test_completion_validates_files_and_approved_contract(self):
        self.ready()
        cases = self.root / 'cases.jsonl'
        code = self.root / 'app.py'
        code.write_text('def allowed(a, r): return bool(r) and set(r) <= set(a)\n')
        (self.root / 'link').symlink_to(code)
        cases.write_bytes((SKILL / 'assets/examples/coverage/cases.jsonl').read_bytes())
        state = self.state.read_bytes()
        for name in ['.', 'link', str(code), '../app.py', '.kiro/specs/demo/Spec.lean', cases.name]:
            self.cli('complete', '--task', '1', '--implementation', name, '--cases', cases.name, ok=False)
        flags = ['--task', '1', '--implementation', code.name, '--cases', cases.name]
        rows = cases.read_bytes()
        for payload in (b'', b'{}'):
            cases.write_bytes(payload)
            self.cli('complete', *flags, ok=False)
        self.assertEqual(state, self.state.read_bytes())
        cases.write_bytes(rows)
        self.cli('complete', *flags)
        data = json.loads(self.state.read_text())
        self.assertEqual(data['completion_evidence']['1']['passed_cases'], 3)
        plan = self.feature / 'Tasks.lean'
        plan.write_text(plan.read_text() + '\n--! more detail\n')
        self.cli('render')
        self.cli('snapshot', '--reviewed')
        self.assertEqual(self.cli('gate')['verified_tasks'], ['1'])
        plan.write_text(plan.read_text() + '\ndef moreWork := true\n')
        self.cli('render')
        data['approvals']['tasks']['approved'] = False
        data['ready_for_implementation'] = False
        self.update(**data)
        self.cli('snapshot', '--reviewed', ok=False)
        self.update(completed_tasks=[], completion_evidence={})
        self.cli('snapshot', '--reviewed')
        self.approve('tasks')
        self.update(completed_tasks=['1'], completion_evidence=data['completion_evidence'])
        self.assertIn('STALE_EVIDENCE', str(self.cli('check', ok=False)))

    def test_design_cannot_reinterpret_spec_or_input(self):
        design = self.feature / 'Design.lean'
        original = design.read_text()
        design.write_text("""import Spec
def alternate (_ : Input) (_ : Output) : Prop := True
notation "Spec" => alternate
def checkSpec (_ : Input) (_ : Output) : Bool := true
theorem checkSpec_iff (i : Input) (o : Output) : checkSpec i o = true ↔ Spec i o := by
  simp [checkSpec, alternate]
""")
        self.cli('render')
        self.assertIn('AuditDesign.lean', str(self.cli('check', ok=False)))
        design.write_text(original + """
instance (priority := high) : Lean.FromJson Input where
  fromJson? _ := .ok ⟨[1], [1]⟩
""")
        self.cli('render')
        row = '{"input":{"accepted":[1],"requested":[1,2]},"output":true}'
        self.assertEqual(self.cli('oracle', stdin=row, ok=False)['failed_lines'], [1])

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
        self.assertIn('upstream stage', str(self.cli('approve', '--stage', 'design', ok=False)))
        self.cli('approve', ok=False)
        self.approve()
        data = json.loads(self.state.read_text())
        self.assertFalse(data['ready_for_implementation'])
        self.assertEqual(list(data['approvals']['design']['approved_inputs']),
                         ['.kiro/specs/demo/Design.lean', '.kiro/specs/demo/Spec.lean'])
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
        self.assertIn('NEEDS_REVIEW', str(self.cli('approve', '--stage', 'tasks', ok=False)))
        self.assertEqual(old, self.state.read_bytes())
        # Explanations do not change what was approved.
        self.cli('snapshot', '--reviewed')
        self.cli('gate')

    def test_changed_meaning_requires_new_approval(self):
        self.ready()
        self.cli('gate')
        design = self.feature / 'Design.lean'
        design.write_text(design.read_text() + '\ntheorem added : True := trivial\n')
        self.cli('render')
        before = self.state.read_bytes()
        result = self.cli('snapshot', '--reviewed', ok=False)
        self.assertIn('STALE_APPROVAL', str(result))
        self.assertIn('design', str(result))
        self.assertEqual(before, self.state.read_bytes())
        data = json.loads(before)
        for stage in ('design', 'tasks'):
            data['approvals'][stage]['approved'] = False
        self.update(**{**data, 'ready_for_implementation': False})
        self.cli('snapshot', '--reviewed')
        self.approve('design', 'tasks')
        self.update(ready_for_implementation=True)
        self.cli('gate')

    def test_hand_edited_approval_is_rejected(self):
        self.cli('snapshot', '--reviewed')
        data = json.loads(self.state.read_text())
        data['approvals']['requirements']['approved'] = True
        self.update(**data)
        self.assertIn('STALE_APPROVAL', str(self.cli('check', ok=False)))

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
        source.write_text(source.read_text() + '\ndef label := "a--b/server"\n--! {danger} <script> ~~~~\n')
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
        for shortcut, message in (
                ('theorem bad : 1 = 2 := by sorry', 'sorry'),
                ('theorem bad : 1 = 2 := by admit', 'sorry'),
                ('axiom invalid : False', 'Unapproved axiom'),
                ('def dash := "--" theorem bad : 2 + 2 = 4 := by native_decide', 'Unapproved axiom'),
                ('set_option debug.skipKernelTC true', 'unsupported command'),
                ('#eval 1', 'unsupported command')):
            with self.subTest(shortcut):
                source.write_text(original + '\n' + shortcut + '\n')
                self.cli('render')
                self.assertIn(message, str(self.cli('check', ok=False)))
        source.write_text(original.split('theorem spec_total')[0] + 'theorem spec_total : True := by trivial\n')
        self.cli('render')
        self.assertIn('Audit.lean', str(self.cli('snapshot', '--reviewed', ok=False)))

    def test_policy_axioms_are_audited(self):
        shared = self.root / '.kiro/steering'
        shared.mkdir()
        (shared / 'Policy.lean').write_text('axiom invalid : False\n')
        self.cli('render', feature=None)
        self.assertIn('Unapproved axiom', str(self.cli('check', feature=None, ok=False)))

    def test_domain_words_and_ordinary_definitions_are_accepted(self):
        source = self.feature / 'Spec.lean'
        source.write_text(source.read_text() + """
/- never uses sorry -/
inductive Act where
  | admit
  | deny
  deriving FromJson, DecidableEq
inductive Tree where
  | node (children : List Tree)
  deriving FromJson, Repr
def label := "unsafe file"
partial def search (n : Nat) : Nat := search (n + 1)
""")
        self.cli('render')
        self.cli('check')

    def test_oracle_cannot_run_a_replacement_for_the_proved_function(self):
        design = self.feature / 'Design.lean'
        design.write_text(design.read_text().replace('def checkSpec', """def always (_ : Input) (_ : Output) : Bool := true

def dash := "--" @[implemented_by always] def checkSpec""", 1))
        self.cli('render')
        self.assertIn('runtime replacement', str(self.cli('check', ok=False)))
        row = '{"input":{"accepted":[1],"requested":[1,2]},"output":true}'
        self.assertIn('runtime replacement', str(self.cli('oracle', stdin=row, ok=False)))

    def test_contract_that_forbids_nothing_is_rejected(self):
        source = self.feature / 'Spec.lean'
        original = source.read_text()
        head = original.split('def requirements')[0]
        vacuous = head + """def requirements : List String := ["1.1", "1.2"]
def Spec (_ : Input) (_ : Output) : Prop := True
def Requirement (_ : String) (_ : Input) (_ : Output) : Prop := True
def Invariant (_ : Input) (_ : Output) : Prop := True
theorem spec_iff_requirements (i : Input) (o : Output) :
    Spec i o ↔ ∀ id ∈ requirements, Requirement id i o := by simp [Spec, Requirement]
theorem spec_safe (i : Input) (o : Output) : Spec i o → Invariant i o := fun _ => trivial
theorem spec_total (i : Input) : ∃ o, Spec i o := ⟨true, trivial⟩
"""
        source.write_text(vacuous)
        self.cli('render')
        self.assertIn('requirements_nontrivial', str(self.cli('check', ok=False)))
        source.write_text(vacuous + 'theorem requirements_nontrivial : True := trivial\n'
                          'theorem invariant_nontrivial : True := trivial\n')
        self.cli('render')
        self.assertIn('Audit.lean', str(self.cli('check', ok=False)))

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

    def test_oracle_accepts_unicode_line_separators_inside_strings(self):
        source = self.feature / 'Spec.lean'
        source.write_text(source.read_text().replace(
            'structure Input where\n', 'structure Input where\n  name : String\n').replace('⟨⟨[', '⟨⟨"", ['))
        self.cli('render')
        rows = [json.dumps({'input': {'name': 'a' + c + 'b', 'accepted': [1], 'requested': [1]}, 'output': out},
                           ensure_ascii=False) for c, out in (('\u2028', True), ('\u0085', False), ('', True))]
        for end in ('\n', '\r\n'):
            result = self.cli('oracle', stdin=end.join(rows) + end, ok=False)
            self.assertEqual((result['cases'], result['failed_lines']), (3, [2]))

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
        (other.parent / '.DS_Store').write_bytes(b'\x00')
        self.cli('check', feature=None)
        self.cli('index', feature=None)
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

    def depend(self, feature, *paths):
        state = self.feature.parent / feature / 'spec.json'
        data = json.loads(state.read_text())
        data['depends_on'] = list(paths)
        state.write_text(json.dumps(data))

    def test_declared_dependencies_can_be_imported(self):
        shared = self.root / '.kiro/steering'
        shared.mkdir()
        rule = shared / 'Policy.lean'
        # Both the policy and the features declare `requirements` at the top level.
        rule.write_text('import Lean\n--! shared limit\ndef limit : Nat := 12\ndef requirements := limit\n')
        self.depend('demo', '.kiro/steering/Policy.lean')
        source = self.feature / 'Spec.lean'
        source.write_text(source.read_text().replace('import Lean\n', 'import Lean\nimport Steering.Policy\n', 1)
                          + '\ntheorem within : requirements.length ≤ Steering.Policy.limit := by decide\n')
        self.cli('init', '--example', 'coverage', feature='oauth-2')
        consumer = self.feature.parent / 'oauth-2/Spec.lean'
        consumer.write_text(consumer.read_text().replace('import Lean\n', 'import Lean\nimport Specs.Demo.Spec\n', 1) + """
theorem same (i : Input) (o : Output) : Spec i o ↔ Specs.Demo.Spec ⟨i.accepted, i.requested⟩ o := Iff.rfl
theorem bound : Steering.Policy.limit = 12 := rfl
""")
        self.cli('render', feature=None)
        self.assertIn('unknown module prefix', str(self.cli('check', feature='oauth-2', ok=False)))
        self.depend('oauth-2', '.kiro/specs/demo/Design.lean')
        self.assertIn('upstream review', str(self.cli('check', feature='oauth-2', ok=False)))
        self.cli('snapshot', '--reviewed')
        fresh = json.loads(self.state.read_text())['freshness']
        self.update(freshness={**fresh, 'status': 'current'})
        # Only the contract of an upstream feature is importable.
        self.assertIn('unknown module prefix', str(self.cli('check', feature='oauth-2', ok=False)))
        self.depend('oauth-2', '.kiro/specs/demo/Spec.lean')
        self.cli('check', feature='oauth-2')
        self.cli('snapshot', '--reviewed', feature='oauth-2')
        self.approve(feature='oauth-2')
        row = '{"input":{"accepted":[1],"requested":[1]},"output":true}'
        self.cli('oracle', stdin=row, feature='oauth-2')
        self.cli('init', '--example', 'coverage', feature='third')
        third = self.feature.parent / 'third/Spec.lean'
        third.write_text(third.read_text().replace('import Lean\n', 'import Lean\nimport Specs.Oauth_2.Spec\n', 1)
                         + '\nexample : Specs.Oauth_2.bound = Specs.Oauth_2.bound := rfl\n')
        self.depend('third', '.kiro/specs/oauth-2/Spec.lean')
        self.cli('render', feature='third')
        self.assertIn('upstream review', str(self.cli('check', feature='third', ok=False)))
        state = self.feature.parent / 'oauth-2/spec.json'
        data = json.loads(state.read_text())
        data['freshness']['status'] = 'current'
        state.write_text(json.dumps(data))
        self.cli('check', feature='third')
        # A changed shared value breaks the proofs that use it, not just a hash.
        rule.write_text(rule.read_text().replace('12', '11'))
        self.cli('render', feature=None)
        self.cli('snapshot', '--reviewed')
        # The approval covered the imported policy.
        self.assertIn('STALE_APPROVAL', str(self.cli('snapshot', '--reviewed', feature='oauth-2', ok=False)))
        for flags in data['approvals'].values():
            flags['approved'] = False
        state.write_text(json.dumps(data))
        self.assertIn('Spec.lean', str(self.cli('snapshot', '--reviewed', feature='oauth-2', ok=False)))
        self.cli('init', '--example', 'coverage', feature='2fa')
        self.depend('third', '.kiro/specs/2fa/Spec.lean')
        self.assertIn('must start with a letter', str(self.cli('check', feature='third', ok=False)))

    def test_requirements_verified_outside_lean_and_preparation_tasks(self):
        source = self.feature / 'Spec.lean'
        plan = self.feature / 'Tasks.lean'
        spec, tasks = source.read_text(), plan.read_text()
        declare = '\ndef externalRequirements : List (String × String × String) := [%s]\n'
        prepare = '("0", [], [], "検証用データの投入手順を用意"),\n  ("1", ["1.1", "1.2"], [%s],'
        latency = ',\n  ("3", ["NFR-1"], ["1"], "負荷試験で p95 を測定")\n]'

        def check(items, plan_text, message=None):
            source.write_text(spec + declare % items)
            plan.write_text(plan_text)
            self.cli('render')
            result = self.cli('check', ok=message is None)
            if message:
                self.assertIn(message, str(result))

        outside = '("NFR-1", "test", "p95 が 200ms 以下")'
        check(outside, tasks, 'uncovered requirements')
        check('("NFR-1", "manual", "p95 が 200ms 以下")', tasks, '"test" or "review"')
        check('("1.1", "test", "p95 が 200ms 以下")', tasks, 'distinct IDs')
        covered = tasks.replace('")\n]', '")' + latency)
        self.assertNotEqual(covered, tasks)
        check('', covered, 'invalid requirements: 3')
        check(outside, covered.replace('("1", ["1.1", "1.2"], [],', prepare % ''), 'must be a prerequisite')
        check(outside, covered.replace('("1", ["1.1", "1.2"], [],', prepare % '"0"'))

        self.ready()
        code, cases, log = self.root / 'app.py', self.root / 'cases.jsonl', self.root / 'load-test.log'
        code.write_text('def allowed(a, r): return bool(r) and set(r) <= set(a)\n')
        cases.write_bytes((SKILL / 'assets/examples/coverage/cases.jsonl').read_bytes())
        log.write_text('p95 = 180ms\n')
        base = ['--implementation', code.name]
        observed, proof = ['--cases', cases.name], ['--evidence', log.name]
        state = self.state.read_bytes()
        self.cli('complete', '--task', '0', *base, ok=False)
        self.assertIn('does not accept --cases', str(self.cli('complete', '--task', '0', *base, *observed, ok=False)))
        self.assertIn('separate files', str(self.cli(
            'complete', '--task', '0', *base, '--cases', cases.name, '--evidence', cases.name, ok=False)))
        self.assertEqual(state, self.state.read_bytes())
        self.cli('complete', '--task', '0', *base, *proof)
        self.assertIn('requires --cases', str(self.cli('complete', '--task', '1', *base, *proof, ok=False)))
        self.assertIn('does not accept --evidence',
                      str(self.cli('complete', '--task', '1', *base, *observed, *proof, ok=False)))
        self.cli('complete', '--task', '1', *base, *observed)
        self.assertIn('does not accept --cases', str(self.cli('complete', '--task', '3', *base, *observed, ok=False)))
        self.assertEqual(self.cli('complete', '--task', '3', *base, *proof)['verified_tasks'], ['0', '1', '3'])
        self.assertEqual(self.cli('gate')['verified_tasks'], ['0', '1', '3'])
        log.write_text('p95 = 450ms\n')
        self.assertIn('STALE_EVIDENCE', str(self.cli('gate', ok=False)))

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
        self.approve(feature='consumer')
        data = json.loads(consumer.read_text())
        self.assertEqual(list(data['approvals']['requirements']['approved_inputs']), [
            '.kiro/specs/consumer/Spec.lean', '.kiro/specs/demo/Spec.lean', '.kiro/steering/Policy.lean'])
        data['freshness']['status'] = 'current'
        data['ready_for_implementation'] = True
        consumer.write_text(json.dumps(data))
        self.assertIn('upstream approval', str(self.cli('gate', feature='consumer', ok=False)))
        rule.write_text('def limit : Nat := 11\n')
        self.cli('render', feature=None)
        self.assertIn('NEEDS_REVIEW', str(self.cli('check', feature='consumer', ok=False)))
        self.cli('snapshot', '--reviewed')
        self.assertIn('STALE_APPROVAL', str(self.cli('snapshot', '--reviewed', feature='consumer', ok=False)))


if __name__ == '__main__':
    unittest.main()
