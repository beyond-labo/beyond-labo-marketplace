"""Behavioral checks for relocatable distribution and project settings updates."""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
PLUGIN = SKILL.parents[1]
spec = importlib.util.spec_from_file_location('setup_project', SKILL / 'scripts/setup_project.py')
setup_project = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup_project)


def files(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*') if p.is_file()}


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / 'consumer'
        self.project.mkdir()

    def test_plan_is_readonly_and_install_does_not_create_spec_or_agents(self):
        result = setup_project.setup(self.project)
        self.assertEqual({Path(f['path']).name for f in result['files']},
                         {'lean-toolchain', 'Spec.lean', 'Design.lean', 'Tasks.lean', 'init.json', 'Policy.lean'})
        self.assertEqual(files(self.project), {})
        setup_project.setup(self.project, apply=True)
        self.assertFalse((self.project / '.kiro/specs').exists())
        self.assertFalse((self.project / 'AGENTS.md').exists())
        self.assertFalse((self.project / '.codex').exists())
        before = files(self.project)
        setup_project.setup(self.project, apply=True)
        self.assertEqual(files(self.project), before)

    def test_update_managed_only_and_preserve_existing_customizations(self):
        assets = self.root / 'assets'
        shutil.copytree(SKILL / 'assets', assets)
        custom = self.project / '.kiro/settings/templates/specs/Design.lean'
        custom.parent.mkdir(parents=True)
        custom.write_text('custom template')
        setup_project.setup(self.project, apply=True, assets=assets)
        profile = self.project / '.kiro/settings/lean-toolchain'
        template = assets / 'settings/templates/specs/Design.lean'
        template.write_text('new upstream template')
        (assets / 'settings/lean-toolchain').write_text('new upstream profile')
        result = setup_project.setup(self.project, apply=True, assets=assets)
        self.assertEqual(custom.read_text(), 'custom template')
        self.assertEqual(profile.read_text(), 'new upstream profile')
        self.assertEqual(result['preserved_local'], 1)
        profile.write_text('local profile edits')
        (assets / 'settings/lean-toolchain').write_text('next upstream profile')
        setup_project.setup(self.project, apply=True, assets=assets)
        self.assertEqual(profile.read_text(), 'local profile edits')

    def test_symlink_preflight_prevents_any_write(self):
        outside = self.root / 'outside'
        outside.mkdir()
        (self.project / '.kiro').symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            setup_project.setup(self.project, apply=True)
        self.assertEqual(files(outside), {})

    def test_malformed_install_state_prevents_write(self):
        state = self.project / setup_project.STATE
        state.parent.mkdir(parents=True)
        state.write_text('[]')
        before = files(self.project)
        with self.assertRaises(ValueError):
            setup_project.setup(self.project, apply=True)
        self.assertEqual(files(self.project), before)

    def test_relocated_plugin_templates_links_and_cli(self):
        relocated = self.root / 'cache with spaces' / 'okf-sdd'
        shutil.copytree(PLUGIN, relocated, ignore=shutil.ignore_patterns('__pycache__'))
        skill = relocated / 'skills/kiro-spec-sync'
        for doc in relocated.rglob('*.md'):
            text = re.sub(r'```.*?```', '', doc.read_text(), flags=re.S)
            for target in re.findall(r'\[[^\]]*\]\(([^\s)]+)\)', text):
                if ':' in target or target.startswith('#'):
                    continue
                path = (doc.parent / target.split('#')[0]).resolve()
                self.assertTrue(path.is_relative_to(relocated), (doc, target))
                self.assertTrue(path.exists(), (doc, target))
        subprocess.run([sys.executable, str(skill / 'scripts/setup_project.py'), '--root', str(self.project), '--apply'], check=True, stdout=subprocess.DEVNULL)
        cli = [sys.executable, str(skill / 'scripts/okf.py')]
        flags = ['--root', str(self.project), '--feature', 'sample']
        subprocess.run(cli + ['init', '--example', 'coverage'] + flags, check=True, capture_output=True)
        before = files(self.project)
        result = subprocess.run(cli + ['check'] + flags, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(files(self.project), before)
        self.assertEqual(json.loads(result.stdout)['scanned_specs'], 1)
        self.assertFalse(list(self.project.rglob('*.md')))
        self.assertEqual(len(list(self.project.rglob('*.mdx'))), 3)
        for doc in self.project.rglob('*.mdx'):
            self.assertEqual(doc.read_bytes(), (skill / 'assets/examples/coverage' / doc.name).read_bytes())


if __name__ == '__main__':
    unittest.main()
