"""Collect public GitHub issue states without changing scientific review status."""
import argparse
import datetime as dt
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def fetch(url):
    match = re.fullmatch(r'https://github.com/([\w.-]+/[\w.-]+)/issues/(\d+)', url)
    if not match:
        raise ValueError('Unsupported issue URL')
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'OAKE-fairness', 'X-GitHub-Api-Version': '2022-11-28'}
    if os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urlopen(Request(f'https://api.github.com/repos/{match[1]}/issues/{match[2]}', headers=headers), timeout=15) as response:
        data = json.load(response)
    if data.get('pull_request') or data.get('state') not in ('open', 'closed') or data.get('number') != int(match[2]):
        raise ValueError('Unexpected issue response')
    return {k: data.get(k) for k in ('state', 'state_reason', 'updated_at', 'closed_at')}


def collect(registry, previous, observed, getter=fetch):
    result = {'schema_version': 1, 'issues': {}}
    for key, ref in registry['issues'].items():
        old = previous.get('issues', {}).get(key, {})
        history = list(old.get('history', [])) if old.get('url') == ref['url'] else []
        try:
            current = getter(ref['url'])
            if not history or any(history[-1].get(k) != v for k, v in current.items()):
                history.append(dict(current, observed_at=observed))
            status = 'available'
        except Exception as error:
            print(f'{key}: collection failed ({type(error).__name__})')
            status = 'stale' if history else 'unavailable'
        result['issues'][key] = {'url': ref['url'], 'collection_status': status, 'history': history}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--pending', type=Path)
    args = parser.parse_args()
    path = args.root / 'data/fairness/upstream-issues.json'
    previous = json.loads(path.read_text()) if path.exists() else {}
    if args.pending and args.pending.exists():
        pending = json.loads(args.pending.read_text())
        for key, entry in pending.get('issues', {}).items():
            old = previous.setdefault('issues', {}).get(key, {})
            if entry.get('url') == old.get('url'):
                combined = {json.dumps(item, sort_keys=True): item for item in old.get('history', []) + entry.get('history', [])}
                entry['history'] = sorted(combined.values(), key=lambda item: item['observed_at'])
            previous['issues'][key] = entry
    registry = json.loads((args.root / 'config/fairness-issues.json').read_text())
    result = collect(registry, previous, dt.datetime.now(dt.timezone.utc).isoformat())
    path.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
