"""Require successful push validations for the exact main commit."""
import argparse
import json
import subprocess
import time

WORKFLOWS = ('quality-checks.yml', 'owl-validation.yml')


def validation_state(sha):
    states = []
    for workflow in WORKFLOWS:
        runs = json.loads(subprocess.check_output([
            'gh', 'run', 'list', '--workflow', workflow, '--branch', 'main',
            '--event', 'push', '--commit', sha, '--limit', '20',
            '--json', 'databaseId,headSha,status,conclusion',
        ], text=True))
        matching = [r for r in runs if r['headSha'] == sha]
        if not matching:
            states.append('waiting')
            continue
        latest = max(matching, key=lambda r: r['databaseId'])
        states.append(latest['conclusion'] if latest['status'] == 'completed' else 'waiting')
    if any(s not in ('success', 'waiting') for s in states):
        return 'failed'
    return 'success' if all(s == 'success' for s in states) else 'waiting'


def wait(sha, timeout):
    deadline = time.monotonic() + timeout
    while True:
        state = validation_state(sha)
        print(f'{sha}: {state}', flush=True)
        if state == 'success':
            return
        if state == 'failed' or time.monotonic() >= deadline:
            raise SystemExit('Both main push validations must succeed before publication.')
        time.sleep(15)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('sha')
    parser.add_argument('--timeout', type=int, default=600)
    args = parser.parse_args()
    wait(args.sha, args.timeout)
