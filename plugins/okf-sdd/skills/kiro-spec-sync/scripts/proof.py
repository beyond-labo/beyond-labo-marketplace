"""Compile a trusted feature in isolation, then run plugin-owned obligations."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
TOOLCHAIN = (HERE.parent / 'assets/settings/lean-toolchain').read_text().strip()
STAGES = {'requirements': 'Spec', 'design': 'Design', 'tasks': 'Tasks'}
AUDITS = {'Spec': 'Audit', 'Design': 'AuditDesign', 'Tasks': 'AuditTasks'}


def run(directory, *args, stdin=''):
    env = dict(os.environ, LEAN_PATH=str(directory), ELAN_TOOLCHAIN=TOOLCHAIN)
    result = subprocess.run(['lean', *args], cwd=directory, env=env, input=stdin,
                            capture_output=True, text=True, timeout=90)
    if result.returncode:
        raise ValueError((result.stdout + result.stderr).strip() or 'Lean failed')
    return result.stdout


# Match simple strings as a unit so delimiters within them are never read as syntax.
BOUNDARY = re.compile(r'''--|/-|«|r#*"|!\s*"|'"|"{3}|"[^"\\]*"|"''')


def split_source(text):
    """Ignore only blank and explanation lines known to be outside Lean literals."""
    code, notes = [], []
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if line.startswith('--!'):
            notes.append(line[3:].strip())
            continue
        if not line.strip(' \t'):
            continue
        for match in BOUNDARY.finditer(line):
            token = match.group()
            if token == '--':
                break
            if token.startswith('"') and len(token) > 1 and token != '"""':
                continue
            # Rendering also runs on uncompiled templates. Rather than guessing
            # where a complex token ends, retain the rest of the file verbatim.
            return code + lines[i:], notes
        code.append(line)
    return code, notes


def check_source(path):
    # AuditCommon.lean inspects axioms and runtime replacements in the compiled module.
    # Only constructs that leave no trace there are rejected by text. This is not a sandbox.
    for line in split_source(path.read_text())[0]:
        if re.search(r'#(eval|exit)\b|\b(run_cmd|run_elab|run_meta)\b|\bdebug\.skipKernelTC\b|'
                     r'\{\{[A-Z_]+\}\}', line):
            raise ValueError(f'{path.name}: unresolved template or unsupported command: {line.strip()}')


def emitted(log, prefix):
    values = [line[len(prefix):] for line in log.splitlines() if line.startswith(prefix)]
    if len(values) != 1:
        raise ValueError('missing or ambiguous Lean output: ' + prefix)
    return json.loads(values[0])


def ids(values):
    return (isinstance(values, list) and all(isinstance(v, str) and v.strip() for v in values)
            and len(values) == len(set(values)))


def plan(requirements, tasks, completed):
    if not ids(requirements) or not requirements:
        raise ValueError('expected nonempty, distinct requirement IDs')
    if not ids(completed):
        raise ValueError('invalid completed_tasks')
    if tasks is None:
        if completed:
            raise ValueError('completed tasks without Tasks.lean')
        return {}
    dependencies = {}
    seen, covered = set(), set()
    for task, (refs, (deps, work)) in tasks:
        if not task.strip() or task in seen or not work.strip():
            raise ValueError('empty/duplicate task or missing work: ' + task)
        if not ids(refs) or not refs or set(refs) - set(requirements):
            raise ValueError('invalid requirements: ' + task)
        if not ids(deps) or set(deps) - seen:
            raise ValueError('task depends on unknown, cyclic or later task: ' + task)
        if task in completed and set(deps) - set(completed):
            raise ValueError('unfinished prerequisites: ' + task)
        if task in completed:
            dependencies[task] = deps
        covered.update(refs)
        seen.add(task)
    if set(requirements) != covered or set(completed) - seen:
        raise ValueError('uncovered requirements or unknown completed_tasks')
    return dependencies


def compile_sources(sources, completed, rows=None, *, policy=False):
    with tempfile.TemporaryDirectory(prefix='lean-sdd-') as temp:
        directory = Path(temp).resolve()
        version = TOOLCHAIN.split(':v')[1]
        if not re.search(r'\bversion ' + re.escape(version) + r'[,)]', run(directory, '--version')):
            raise ValueError('required toolchain: ' + TOOLCHAIN)
        shutil.copyfile(HERE / 'AuditCommon.lean', directory / 'AuditCommon.lean')
        run(directory, '-o', 'AuditCommon.olean', 'AuditCommon.lean')
        requirements, tasks = None, None
        for path in sources:
            check_source(path)
            shutil.copyfile(path, directory / path.name)
            run(directory, '-DwarningAsError=true', '-o', path.stem + '.olean', path.name)
            if policy or path.stem not in AUDITS:
                (directory / 'audit-module.lean').write_text(
                    f'import AuditCommon\nimport {path.stem}\nrun_cmd auditModule `{path.stem}\n')
                run(directory, '-DwarningAsError=true', 'audit-module.lean')
                continue
            audit = AUDITS[path.stem] + '.lean'
            shutil.copyfile(HERE / audit, directory / audit)
            output = ['-o', 'Audit.olean'] if path.stem == 'Spec' else []
            log = run(directory, '-DwarningAsError=true', *output, audit)
            if path.stem == 'Design':
                shutil.copyfile(HERE / 'Runner.lean', directory / 'Runner.lean')
                if rows is None:
                    run(directory, '-DwarningAsError=true', '--run', 'Runner.lean')
            if path.stem == 'Spec':
                requirements = emitted(log, 'REQUIREMENTS ')
            elif path.stem == 'Tasks':
                tasks = emitted(log, 'TASKS ')
        dependencies = plan(requirements, tasks, completed) if requirements is not None else {}
        failed = []
        if rows is not None:
            answers = run(directory, '-DwarningAsError=true', '--run', 'Runner.lean', stdin='\n'.join(rows) + '\n').splitlines()
            if len(answers) != len(rows) or any(a not in ('true', 'false') for a in answers):
                raise ValueError('invalid oracle result')
            failed = [i for i, answer in enumerate(answers, 1) if answer != 'true']
        return dependencies, failed
