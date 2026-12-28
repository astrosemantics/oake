"""Offline-first STARS4ALL source evidence prototype; no publication."""
import argparse
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import urlopen
from rdflib import Graph, Namespace, Literal, URIRef, RDF
from rdflib.namespace import DCTERMS, PROV, XSD

BASE = 'https://api.stars4all.eu/'
WINDOWS = ('1h', '24h', '7d')
EX = Namespace('urn:oake:prototype:stars4all:')

def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()

def parse(raw, inventory=False):
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError('Expected JSON array')
    ids = []
    for item in data:
        value = item.get('name') if inventory and isinstance(item, dict) else item if not inventory else None
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Invalid source identifier')
        ids.append(value)
    return ids

# Explicit allowlist: source claims, not verified instrument properties.
FIELDS = ('zero_point', 'filters', 'info_tess.zero_point', 'info_tess.filters',
          'info_tess.period', 'info_location.country', 'country')

def field_value(row, path):
    value = row
    for part in path.split('.'):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return None
    if isinstance(value, str) and (not value.strip() or len(value) > 200):
        return None
    return value

def describe(g, raw, snap):
    counts = {field: 0 for field in FIELDS}
    for index, row in enumerate(json.loads(raw)):
        ref = EX['identifier:'+digest(row['name'])]
        record = EX['record:'+digest(str(snap)+'\n'+str(index))]
        g.add((record, RDF.type, EX.InventoryRecord))
        g.add((record, RDF.type, PROV.Entity))
        g.add((record, EX.identifier, ref))
        g.add((record, EX.rowIndex, Literal(index)))
        g.add((record, PROV.wasDerivedFrom, snap))
        for field in FIELDS:
            value = field_value(row, field)
            if value is None: continue
            claim = EX['claim:'+digest(str(record)+'\n'+field)]
            g.add((claim, RDF.type, EX.FieldClaim))
            g.add((claim, RDF.type, PROV.Entity))
            g.add((claim, EX.sourceField, Literal(field)))
            g.add((claim, RDF.value, Literal(value)))
            g.add((claim, PROV.wasDerivedFrom, record))
            counts[field] += 1
    return counts

def build(snapshots):
    g = Graph(); g.bind('prov', PROV); g.bind('dcterms', DCTERMS); g.bind('pilot', EX)
    sets = {}; counts = {}
    for key in ('inventory', *WINDOWS):
        raw, retrieved = snapshots[key]
        ids = parse(raw, key == 'inventory'); sets[key] = set(ids)
        counts[key] = {'records': len(ids), 'distinct': len(sets[key]), 'duplicates': len(ids)-len(sets[key])}
        endpoint = BASE + ('photometers' if key == 'inventory' else 'photometers_emitting?subtract='+key)
        snap = EX['snapshot:'+digest(key+'\n'+hashlib.sha256(raw).hexdigest()+'\n'+str(retrieved))]
        g.add((snap, RDF.type, PROV.Entity)); g.add((snap, DCTERMS.source, URIRef(endpoint)))
        g.add((snap, EX.sha256, Literal(hashlib.sha256(raw).hexdigest())))
        g.add((snap, EX.window, Literal(key)))
        if retrieved: g.add((snap, PROV.generatedAtTime, Literal(retrieved, datatype=XSD.dateTime)))
        for identifier in sets[key]:
            ref = EX['identifier:'+digest(identifier)]
            g.add((ref, RDF.type, EX.SourceIdentifier)); g.add((ref, DCTERMS.identifier, Literal(identifier)))
            evidence = EX['evidence:'+digest(str(snap)+'\n'+identifier)]
            g.add((evidence, RDF.type, EX.SourceEvidence)); g.add((evidence, EX.identifier, ref)); g.add((evidence, PROV.wasDerivedFrom, snap))
        if key == 'inventory': field_counts = describe(g, raw, snap)
    for key in WINDOWS:
        counts[key].update(matches=len(sets[key]&sets['inventory']), unmatched=len(sets[key]-sets['inventory']), inventory_without_match=len(sets['inventory']-sets[key]))
    return g, {'counts': counts, 'field_claim_counts': field_counts, 'nested_windows': sets['1h'] <= sets['24h'] <= sets['7d'], 'retrieval_times': {k:v[1] for k,v in snapshots.items()}, 'publication_allowed': False}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True); mode.add_argument('--input', type=Path); mode.add_argument('--live', action='store_true')
    p.add_argument('--output', type=Path, required=True); args = p.parse_args()
    if args.output.exists(): p.error('Output directory must not exist; use a new private directory')
    snapshots = {}
    for key in ('inventory', *WINDOWS):
        if args.live:
            endpoint = BASE + ('photometers' if key == 'inventory' else 'photometers_emitting?subtract='+key)
            with urlopen(endpoint, timeout=30) as response:
                raw = response.read(10_000_001)
            if len(raw)>10_000_000: raise ValueError('Response too large')
            retrieved = datetime.now(timezone.utc).isoformat()
        else:
            raw = (args.input / ('stars4all-photometers.json' if key=='inventory' else f'stars4all-emitting-{key}.json')).read_bytes(); retrieved = None
        snapshots[key] = raw, retrieved
    graph, metrics = build(snapshots)
    from pyshacl import validate
    shapes = Path(__file__).resolve().parents[1]/'shapes/stars4all-prototype.ttl'
    conforms, _, report = validate(graph, shacl_graph=str(shapes))
    if not conforms: raise ValueError(report)
    metrics['shacl_conforms'] = True
    args.output.mkdir(parents=True, mode=0o700)
    graph.serialize(args.output/'graph.ttl', format='turtle')
    (args.output/'metrics.json').write_text(json.dumps(metrics, indent=2)+'\n', encoding='utf-8')

if __name__ == '__main__': main()
