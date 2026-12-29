"""Remote collection preparation. Real network access remains disabled."""
import json
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from scripts.stars4all_connector import BASE, WINDOWS, parse
from scripts.stars4all_pipeline import run, atomic_json, timestamp

LIMIT = 10_000_000
ENDPOINTS = {k: BASE + ('photometers' if k == 'inventory' else 'photometers_emitting?subtract=' + k) for k in ('inventory', *WINDOWS)}

class TransientError(Exception):
    """Transport adapter may signal a retryable failure (timeout, 429, 5xx)."""


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def disabled_transport(url, timeout, limit):
    raise PermissionError('Remote access disabled pending provider approval')


def collect(output, *, transport=disabled_transport, clock=utcnow, sleep=time.sleep):
    """Collect using an injected test transport; no built-in HTTP adapter.

    Transport contract: return bytes for a successful JSON response, enforce
    timeout and byte limit, raise TransientError for retryable failures.
    Use a dedicated private output directory and a single collector process.
    """
    output = Path(output)
    output.mkdir(mode=0o700, parents=True, exist_ok=True)
    status = {'mode': 'simulated' if transport is not disabled_transport else 'disabled',
              'attempted_at': timestamp(clock()), 'endpoints': {}, 'publication_allowed': False}
    try:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)
            times = {}
            for key, url in ENDPOINTS.items():
                entry = status['endpoints'][key] = {'attempts': 0, 'status': 'failed'}
                for attempt in range(3):
                    entry['attempts'] += 1
                    try:
                        raw = transport(url, timeout=30, limit=LIMIT)
                        break
                    except TransientError:
                        if attempt == 2: raise
                        sleep(2 ** attempt)
                if not isinstance(raw, bytes) or len(raw) > LIMIT:
                    raise ValueError('Invalid response size or type')
                parse(raw, inventory=key == 'inventory')
                times[key] = timestamp(clock())
                entry.update(status='received', retrieved_at=times[key])
                name = 'stars4all-photometers.json' if key == 'inventory' else f'stars4all-emitting-{key}.json'
                (source / name).write_bytes(raw)
            (source / 'retrieval-times.json').write_text(json.dumps(times), encoding='utf-8')
            pointer = run(source, output)
            status.update(status='success', snapshot=pointer['snapshot'], last_successful_retrieval=min(times.values()))
            return pointer
    except Exception:
        status['status'] = 'failed'
        raise
    finally:
        status['completed_at'] = timestamp(clock())
        atomic_json(output / 'collection-status.json', status)


def freshness(output, now):
    """Age of oldest response in last validated snapshot, not sensor health."""
    output = Path(output)
    if not (output / 'latest.json').exists(): return None
    pointer = json.loads((output / 'latest.json').read_text())
    manifest = json.loads((output / 'snapshots' / pointer['snapshot'] / 'manifest.json').read_text())
    oldest = min(datetime.fromisoformat(timestamp(v['retrieved_at'])) for v in manifest.values())
    return (datetime.fromisoformat(timestamp(now)) - oldest).total_seconds()
