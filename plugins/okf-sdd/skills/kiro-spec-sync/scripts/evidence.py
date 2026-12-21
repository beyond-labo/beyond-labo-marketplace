"""Validate completion records and prepare observed cases for the Lean oracle."""
import hashlib
import json
from pathlib import Path

from proof import ids


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON key')
    return obj


def safe(root, path):
    for part in path.relative_to(root).parts:
        if part in ('..', '.') or (root / part).is_symlink():
            raise ValueError('unsafe path: ' + str(path))
        root = root / part
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def oracle_rows(text):
    # JSON strings may contain Unicode separators that splitlines() would split.
    rows = text.removesuffix('\n').split('\n')
    if rows == ['']:
        raise ValueError('no oracle cases')
    for i, row in enumerate(rows, 1):
        item = json.loads(row, object_pairs_hook=unique)
        if not isinstance(item, dict) or set(item) != {'input', 'output'}:
            raise ValueError('invalid oracle case: ' + str(i))
    return rows


def evidence_file(root, name):
    relative = Path(name) if isinstance(name, str) else Path()
    if not relative.parts or relative.is_absolute() or str(relative) != name:
        raise ValueError('expected a repository-relative evidence path')
    path = safe(root, root / relative)
    if (relative.parts[0].lower() in ('.kiro', '.git')
            or path.suffix.lower() in ('.md', '.mdx') or not path.is_file() or not path.stat().st_size):
        raise ValueError('invalid evidence file: ' + name)
    return path


def record(root, task, approved, implementation, cases):
    if not implementation or not ids(implementation):
        raise ValueError('expected distinct implementation files')
    observations = evidence_file(root, cases)
    files = {}
    for name in implementation:
        path = evidence_file(root, name)
        if path.samefile(observations):
            raise ValueError('observations cannot serve as implementation')
        files[name] = digest(path)
    payload = observations.read_bytes()
    rows = oracle_rows(payload.decode())
    return dict(task=task, contract_sha256=json_digest(approved),
                implementation=files, cases=cases, cases_sha256=hashlib.sha256(payload).hexdigest(),
                passed_cases=len(rows)), rows


def completion_rows(root, spec, request):
    """Stage new evidence in memory only. Replay every recorded case before saving."""
    completed = spec['completed_tasks']
    evidence = spec.get('completion_evidence', {})
    if not ids(completed) or not isinstance(evidence, dict) or set(evidence) != set(completed):
        raise ValueError('UNVERIFIED_TASKS: completed_tasks must match completion_evidence')
    if not completed and not request:
        return []
    flags = spec['approvals']['tasks']
    if not flags['approved']:
        raise ValueError('UNVERIFIED_TASKS: tasks approval required')
    approved = flags['approved_inputs']
    replay = []
    for task in completed:
        saved = evidence[task]
        if not isinstance(saved, dict) or not isinstance(saved.get('implementation'), dict):
            raise ValueError('invalid completion evidence: ' + task)
        expected, rows = record(root, task, approved, list(saved['implementation']), saved.get('cases'))
        # The prerequisite hashes are checked against Tasks.lean after compilation.
        if {k: v for k, v in saved.items() if k != 'prerequisites'} != expected:
            raise ValueError('STALE_EVIDENCE: ' + task)
        replay.extend((task, i, row) for i, row in enumerate(rows, 1))
    if request:
        task, implementation, cases = request
        if task in completed:
            raise ValueError('task already completed: ' + task)
        evidence[task], rows = record(root, task, approved, implementation, cases)
        spec['completion_evidence'] = evidence
        completed.append(task)
        replay.extend((task, i, row) for i, row in enumerate(rows, 1))
    return replay


def bind_prerequisites(spec, dependencies, request):
    """Use Lean's validated topological order to bind transitive completion evidence."""
    records = spec.get('completion_evidence', {})
    for task, deps in dependencies.items():
        hashes = {dep: json_digest(records[dep]) for dep in deps}
        if request and task == request[0]:
            records[task]['prerequisites'] = hashes
        elif records[task].get('prerequisites') != hashes or (request and request[0] in deps):
            raise ValueError('STALE_EVIDENCE: prerequisites of ' + task)
