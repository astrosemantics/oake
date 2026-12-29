"""Private offline snapshot pipeline. No network or publication capability."""
import argparse
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from scripts.stars4all_connector import build, WINDOWS


def timestamp(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Retrieval time must include timezone')
    return dt.astimezone(timezone.utc).isoformat()


def validate_graph(graph):
    from pyshacl import validate
    ok, _, report = validate(graph, shacl_graph=str(Path(__file__).resolve().parents[1] / 'shapes/stars4all-prototype.ttl'))
    if not ok:
        raise ValueError('SHACL validation failed')


def atomic_json(path, value):
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(value, f, indent=2, allow_nan=False)
            f.write('\n'); f.flush(); os.fsync(f.fileno())
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def run(source, output):
    output.mkdir(mode=0o700, parents=True, exist_ok=True)
    archive = output / 'snapshots'; archive.mkdir(mode=0o700, exist_ok=True)
    # Single writer per output directory; stale locks require manual inspection.
    lock = output / '.lock'
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    try:
        times = json.loads((source / 'retrieval-times.json').read_text(encoding='utf-8'))
        snapshots = {}
        for key in ('inventory', *WINDOWS):
            name = 'stars4all-photometers.json' if key == 'inventory' else f'stars4all-emitting-{key}.json'
            with (source / name).open('rb') as f:
                raw = f.read(10_000_001)
            if len(raw) > 10_000_000: raise ValueError('Input too large')
            snapshots[key] = raw, timestamp(times[key])
        manifest = {k: {'sha256': hashlib.sha256(v[0]).hexdigest(), 'retrieved_at': v[1]} for k,v in snapshots.items()}
        graph, metrics = build(snapshots)
        validate_graph(graph)
        metrics.update(shacl_conforms=True, publication_allowed=False, triples=len(graph))
        # Include graph content so changes in transformation do not overwrite history.
        canonical = '\n'.join(sorted(graph.serialize(format='nt').splitlines()))
        identity = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode() + canonical.encode()).hexdigest()
        target = archive / identity
        with tempfile.TemporaryDirectory(dir=archive) as tmp:
            stage = Path(tmp) / 'snapshot'; stage.mkdir(mode=0o700)
            graph.serialize(stage / 'graph.ttl', format='turtle')
            atomic_json(stage / 'metrics.json', metrics)
            atomic_json(stage / 'manifest.json', manifest)
            if not target.exists(): stage.rename(target)
        pointer = {'snapshot': identity, 'metrics': f'snapshots/{identity}/metrics.json', 'graph': f'snapshots/{identity}/graph.ttl', 'validated_at': datetime.now(timezone.utc).isoformat(), 'publication_allowed': False}
        atomic_json(output / 'latest.json', pointer)
        atomic_json(output / 'status.json', {'status': 'success', 'snapshot': identity})
        return pointer
    except Exception:
        atomic_json(output / 'status.json', {'status': 'failed', 'attempted_at': datetime.now(timezone.utc).isoformat()})
        raise
    finally:
        lock.unlink()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    run(args.input, args.output)


if __name__ == '__main__': main()
