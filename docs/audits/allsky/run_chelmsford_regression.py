"""T14.6f: offline orchestration of the ten existing Chelmsford audit tests."""
import argparse
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
TESTS = (
    ('T14.1', 'identity'), ('T14.2', 'history'),
    ('T14.3', 'environment'), ('T14.4', 'software'),
    ('T14.5', 'nightly'), ('T14.6a', 'assembly'),
    ('T14.6b', 'provenance'), ('T14.6c', 'privacy'),
    ('T14.6d', 'shacl'), ('T14.6e', 'shacl_negative'),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, help='Optional report path (outside tracked files recommended)')
    args = parser.parse_args()
    versions = {'python': platform.python_version()}
    for name in ('rdflib', 'owlrl', 'pyshacl'):
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    print('Dependencies:', json.dumps(versions), flush=True)
    report = {'started_utc': datetime.now(timezone.utc).isoformat(),
              'versions': versions, 'tests': []}
    start = time.perf_counter()
    for step, suffix in TESTS:
        script = ROOT / f'test_chelmsford_{suffix}.py'
        print(f'\n=== {step}: {script.name} ===', flush=True)
        tick = time.perf_counter()
        env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONOPTIMIZE='0')
        # Assertions are part of the existing test contracts; do not inherit -O.
        try:
            result = subprocess.run([sys.executable, str(script)], cwd=REPO,
                                    env=env, capture_output=True, text=True,
                                    encoding='utf-8', errors='replace')
            stdout, stderr, code = result.stdout, result.stderr, result.returncode
        except OSError as exc:
            stdout, stderr, code = '', str(exc), None
        print(stdout, end='' if stdout.endswith('\n') or not stdout else '\n')
        if stderr:
            print(stderr, file=sys.stderr)
        marker = f'{step} PASS'
        status = 'PASS' if code == 0 and marker in stdout else 'FAIL'
        report['tests'].append({'id': step, 'script': script.name, 'status': status,
                                'returncode': code, 'seconds': round(time.perf_counter()-tick, 3)})
    passed = sum(t['status'] == 'PASS' for t in report['tests'])
    report.update(passed=passed, total=len(TESTS), status='PASS' if passed == len(TESTS) else 'FAIL',
                  seconds=round(time.perf_counter()-start, 3))
    print('\n=== Regression summary ===')
    for t in report['tests']:
        print(f"{t['id']:8} {t['status']:4} {t['seconds']:9.3f}s")
    print(f"T14.6f {report['status']}. {passed}/{len(TESTS)} tests; {report['seconds']:.3f}s")
    if args.json:
        args.json.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
