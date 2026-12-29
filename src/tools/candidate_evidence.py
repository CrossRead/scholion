#!/usr/bin/env python3
"""Record checks and verify exact local evidence without silently skipping a gate.

    python3 src/tools/candidate_evidence.py record --out /tmp/check.json --level 2 -- python3 src/tools/run_tests.py --suite-only tests.test_view_lifecycle
    python3 src/tools/candidate_evidence.py verify /tmp/check.json

Records use declared development inputs, not mtimes or Git HEAD.
Reviewed structural checks use their dependency boundary and can survive date
changes; unknown and date-dependent checks retain the full same-day boundary.
Verification is same-root and same-environment. It says which check was
performed, not that a whole release passed. Artifacts are explicit --artifact paths.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from importlib import metadata
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

from run_tests import ROOT, environment

DIRECTORIES = ('src', 'tests', 'knowledge', 'docs', 'demo', 'share',
               'agent-plugin', 'ouroboros_plugin', '.github', 'backlog')
EXCLUDED = {'__pycache__', 'node_modules', '.git', '.venv', '.pytest_cache',
            '.mypy_cache', '.ruff_cache', 'dist', 'build'}

# A scope is authorised only for the exact named command, reviewed test runner,
# test and its transitively imported local helper. Any edit to these guards
# initially falls back to the full, calendar-dependent evidence boundary.
STRUCTURAL_CHECKS = {
    'tests.test_view_lifecycle': {
        'level': 2,
        'guards': {
            'tests/test_view_lifecycle.py': '575c9f213aec806f3dc8162ade6b4e872e44e0446818166dd26a300cb49df2fd',
            'tests/support.py': '00ddffde7a6d2d141cfaacd7bbfd38b6bcd74a777bc85a732d2576c4c919b871',
            'tests/__init__.py': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
            'src/tools/run_tests.py': 'e9ef03b6b07e1190f64c80d48bcd95901e1740eca9b60b1d361fed18984e5b56',
        },
        'directories': ['src/scholion/web'],
        'files': ['src/tools/candidate_evidence.py', 'pyproject.toml'],
    },
    'tests.test_no_import_is_left_unused': {
        'level': 1,
        'guards': {
            'tests/test_no_import_is_left_unused.py': '173dc6515344740571e457f2a2e8960f58313133750e6ec3aaa75a0a05dc6f53',
            'tests/support.py': '00ddffde7a6d2d141cfaacd7bbfd38b6bcd74a777bc85a732d2576c4c919b871',
            'tests/__init__.py': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
            'src/tools/run_tests.py': 'e9ef03b6b07e1190f64c80d48bcd95901e1740eca9b60b1d361fed18984e5b56',
        },
        'directories': ['src', 'tests'],
        'suffixes': ['.py'],
        'files': ['src/tools/candidate_evidence.py', 'pyproject.toml'],
    },
}


def check_scope(root: Path, command: list[str], level: int, env: dict) -> dict:
    full = {'kind': 'full', 'calendar_sensitive': True}
    if not isinstance(command, list) or len(command) not in (4, 5):
        return full
    executable = shutil.which(command[0], path=env.get('PATH'))
    if not executable or Path(executable).resolve() != Path(sys.executable).resolve():
        return full
    arguments = command[1:]
    if arguments[:1] == ['-B']:
        arguments = arguments[1:]
    if len(arguments) != 3 or arguments[:2] != ['src/tools/run_tests.py', '--suite-only']:
        return full
    definition = STRUCTURAL_CHECKS.get(arguments[2])
    if not definition or definition['level'] != level:
        return full
    guards = definition['guards']
    if any(not (root / path).is_file() or digest(root / path) != expected
           for path, expected in guards.items()):
        return full
    return {'kind': 'reviewed_structural', 'check': arguments[2], 'calendar_sensitive': False,
            'files': sorted(set(guards) | set(definition['files'])),
            'directories': sorted(definition['directories']), 'suffixes': definition.get('suffixes', [])}


def check_context(env: dict, scope: dict) -> dict:
    value = context(env)
    if not scope['calendar_sensitive']:
        value = {key: item for key, item in value.items() if key not in ('day_utc', 'day_local')}
    return value


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(root: Path, scope: dict | None = None) -> dict:
    """No personal profile or generated reports; every new/deleted public input counts."""
    if scope and scope['kind'] == 'reviewed_structural':
        paths = [root / name for name in scope['files'] if (root / name).is_file()]
        directories = scope['directories']
    else:
        paths = [p for p in root.iterdir() if p.is_file() and
                 (p.suffix in ('.md', '.toml', '.sh', '.cff', '.json') or
                  p.name in ('VERSION', 'NOTICE', 'LICENSE', 'LICENSE-DATA', '.gitignore', '.gitattributes', '.personal_patterns'))]
        directories = DIRECTORIES
    suffixes = (scope or {}).get('suffixes', [])
    for directory in directories:
        paths.extend(p for p in (root / directory).rglob('*') if p.is_file() and
                     ((p.suffix in suffixes) if suffixes else
                      (not EXCLUDED.intersection(p.relative_to(root).parts) and
                       p.suffix not in ('.pyc', '.pyo') and p.name != '.DS_Store')))
    result = {}
    for path in sorted(set(paths)):
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('External input requires an explicit artifact: ' + str(path))
        result[path.relative_to(root).as_posix()] = {
            'sha256': digest(path), 'executable': bool(path.stat().st_mode & 0o111)}
    return result


def context(env: dict) -> dict:
    """Do not record credentials. Known execution switches and tool bytes are explicit."""
    tools = {}
    for name in ('python3', 'python', 'node', 'bash', 'uv', 'claude'):
        found = shutil.which(name, path=env.get('PATH'))
        if found:
            path = Path(found).resolve()
            tools[name] = {'path': str(path), 'sha256': digest(path)}
    keys = ('CI', 'LANG', 'LC_ALL', 'TZ', 'TMPDIR', 'PYTHONPATH', 'PYTHONHASHSEED',
            'PYTHONUTF8', 'PYTHONIOENCODING', 'SOURCE_DATE_EPOCH')
    switches = {k: v for k, v in env.items() if k in keys or k.startswith('SCHOLION_')}
    # Only the test runner's pins and skip flags are expected; do not retain any
    # credentials a caller happened to put under a product-prefixed variable.
    switches = {k: v for k, v in switches.items() if k in keys or k in
                ('SCHOLION_PROFILE_DIR', 'SCHOLION_OFFLINE', 'SCHOLION_LANG',
                 'SCHOLION_GENOME_VCF', 'SCHOLION_GENOME_DIR', 'SCHOLION_GENE_GFF3',
                 'SCHOLION_WORKSTATION') or k.startswith('SCHOLION_SKIP_')}
    packages = []
    for distribution in metadata.distributions():
        # RECORD and metadata change on installation even when a version label
        # was reused. Store digests, not local source URLs or package contents.
        content = '\n'.join(distribution.read_text(name) or '' for name in
                            ('METADATA', 'RECORD', 'direct_url.json'))
        packages.append({'name': distribution.metadata.get('Name', ''),
                         'version': distribution.version,
                         'metadata_sha256': hashlib.sha256(content.encode('utf-8')).hexdigest()})
    packages.sort(key=lambda item: (item['name'], item['version'], item['metadata_sha256']))
    return {'python': sys.version, 'executable': str(Path(sys.executable).resolve()),
            'python_sha256': digest(Path(sys.executable)), 'platform': platform.platform(),
            'day_utc': datetime.now(timezone.utc).date().isoformat(),
            'day_local': datetime.now().date().isoformat(),
            'tools': tools, 'packages': packages, 'switches': switches,
            'environment_sha256': hashlib.sha256(
                json.dumps({k: v for k, v in env.items() if k in
                            (*keys, 'PATH', 'HOME', 'TMP', 'TEMP') or
                            k.startswith(('SCHOLION_', 'PYTHON', 'UV_', 'NODE_', 'LC_'))},
                           sort_keys=True).encode('utf-8')).hexdigest()}


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def record(root: Path, output: Path, command: list[str], level: int,
           artifacts: list[Path], env: dict) -> int:
    root, output = root.resolve(), output.resolve()
    if not command:
        raise ValueError('A check command is required')
    if output.exists() or output.with_suffix('.log').exists():
        raise ValueError('Evidence is append-only; choose a new output filename')
    output.parent.mkdir(parents=True, exist_ok=True)
    scope = check_scope(root, command, level, env)
    before = inputs(root, scope)
    runtime = check_context(env, scope)
    executable = shutil.which(command[0], path=env.get('PATH'))
    if executable is None:
        raise ValueError('Check executable not found: ' + command[0])
    program = Path(executable).resolve()
    artifact_before = {str(p.resolve()): digest(p) for p in [*artifacts, program]}
    log = output.with_suffix('.log')
    started = time.time()
    evidence = {'schema': 2, 'state': 'running', 'root': str(root), 'level': level, 'scope': scope,
                'command': command, 'inputs': before, 'context': runtime,
                'artifacts': artifact_before, 'started': started,
                'release_acceptance': False}
    write_json(output, evidence)
    with log.open('wb') as stream:
        result = subprocess.run(command, cwd=root, env=env, stdin=subprocess.DEVNULL,
                                stdout=stream, stderr=subprocess.STDOUT)
    after_scope = check_scope(root, command, level, env)
    after = inputs(root, scope)
    changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    artifact_after = {name: digest(Path(name)) if Path(name).is_file() else None
                      for name in artifact_before}
    stable = (scope == after_scope and not changed and artifact_before == artifact_after
              and runtime == check_context(env, scope))
    evidence.update(state='complete', exit=result.returncode, finished=time.time(),
                    seconds=time.time() - started, changed_inputs=changed, stable=stable,
                    log=str(log), log_sha256=digest(log))
    write_json(output, evidence)
    return result.returncode or (0 if stable else 2)


def verify(root: Path, evidence: dict, env: dict) -> dict:
    reasons = []
    if evidence.get('schema') not in (1, 2) or evidence.get('state') != 'complete':
        reasons.append('Missing or incomplete record')
    if evidence.get('exit') != 0 or evidence.get('stable') is not True:
        reasons.append('Check failed or inputs changed during execution')
    if evidence.get('root') != str(root.resolve()):
        reasons.append('Different source/package root')
    scope = {'kind': 'full', 'calendar_sensitive': True}
    if evidence.get('schema') == 2:
        scope = check_scope(root, evidence.get('command'), evidence.get('level'), env)
        if scope != evidence.get('scope'):
            reasons.append('Reviewed dependency boundary changed')
    current = inputs(root, scope)
    saved = evidence.get('inputs', {})
    changed = sorted(k for k in current.keys() | saved.keys() if current.get(k) != saved.get(k))
    if changed:
        reasons.append('Input content or membership changed')
    if evidence.get('context') != check_context(env, scope):
        reasons.append('Interpreter, tools, environment or applicable date changed')
    log = Path(evidence.get('log', ''))
    if not log.is_file() or digest(log) != evidence.get('log_sha256'):
        reasons.append('Missing or changed check log')
    for name, value in evidence.get('artifacts', {}).items():
        path = Path(name)
        if not path.is_file() or digest(path) != value:
            reasons.append('Missing or changed artifact: ' + name)
    return {'reusable': not reasons, 'reasons': reasons, 'changed_inputs': changed,
            'command': evidence.get('command'), 'level': evidence.get('level'), 'scope': scope,
            'seconds': evidence.get('seconds'), 'release_acceptance': False,
            'limitations': 'This verifies only the recorded command, including its skips; '
                          'it does not certify other levels, platforms or publication.'}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    run = sub.add_parser('record')
    run.add_argument('--out', type=Path, required=True)
    run.add_argument('--level', type=int, choices=range(1, 6), required=True)
    run.add_argument('--artifact', type=Path, action='append', default=[])
    run.add_argument('command', nargs=argparse.REMAINDER)
    check = sub.add_parser('verify')
    check.add_argument('record', type=Path)
    args = parser.parse_args(argv)
    env = environment()
    if args.action == 'record':
        command = args.command[1:] if args.command[:1] == ['--'] else args.command
        status = record(ROOT, args.out, command, args.level, args.artifact, env)
        print('Recorded check:', args.out, 'exit:', status)
        return status
    report = verify(ROOT, json.loads(args.record.read_text(encoding='utf-8')), env)
    print(json.dumps(report, indent=2))
    return 0 if report['reusable'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
