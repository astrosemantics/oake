"""Offline-first STARS4ALL source evidence prototype; no publication."""
import argparse
import hashlib
import json
from decimal import Decimal, InvalidOperation
from collections import defaultdict
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import urlopen
from rdflib import Graph, Namespace, Literal, URIRef, RDF
from rdflib.namespace import DCTERMS, PROV, XSD, SKOS

SOSA = Namespace("http://www.w3.org/ns/sosa/")
DQV = Namespace("http://www.w3.org/ns/dqv#")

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
          'info_tess.period', 'info_location.country', 'country',
          'info_location.region', 'info_location.sub_region')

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
    organisation_counts = dict(records_with_organisation_name=0, records_without_organisation_name=0)
    for index, row in enumerate(json.loads(raw)):
        ref = EX['identifier:'+digest(row['name'])]
        record = EX['record:'+digest(str(snap)+'\n'+str(index))]
        g.add((record, RDF.type, EX.InventoryRecord))
        g.add((record, RDF.type, PROV.Entity))
        g.add((record, EX.identifier, ref))
        g.add((record, EX.rowIndex, Literal(index)))
        g.add((record, PROV.wasDerivedFrom, snap))
        # Only presence is retained: names may identify individuals.
        org_present = isinstance(field_value(row, 'info_org.name'), str)
        organisation_counts['records_with_organisation_name' if org_present else 'records_without_organisation_name'] += 1
        g.add((record, EX.organisationNamePresent, Literal(org_present)))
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
    return counts, organisation_counts

# Comparison categories are local concepts, not verified sensor properties.
GROUPS = {'zero_point': ('zero_point', 'info_tess.zero_point'),
          'filters': ('filters', 'info_tess.filters'),
          'country': ('country', 'info_location.country'),
          'period': ('info_tess.period',),
          'region': ('info_location.region',),
          'sub_region': ('info_location.sub_region',)}

def comparison_value(group, value):
    if group in ('zero_point', 'period'):
        try:
            number = Decimal(str(value))
            if number.is_finite():
                return number
        except InvalidOperation:
            pass
        return None
    return str(value).strip().casefold()

def qualify(g):
    snapshots = set(g.subjects(EX.window, Literal("inventory")))
    if len(snapshots) != 1:
        raise ValueError("Qualification requires exactly one inventory snapshot")
    snapshot = next(iter(snapshots))
    buckets = defaultdict(lambda: defaultdict(list))
    records = list(g.subjects(RDF.type, EX.InventoryRecord))
    identifiers = {g.value(r, EX.identifier) for r in records}
    for claim in g.subjects(RDF.type, EX.FieldClaim):
        field = str(g.value(claim, EX.sourceField))
        group = next(k for k, fields in GROUPS.items() if field in fields)
        concept = EX['field-category:'+group]
        g.add((concept, RDF.type, SKOS.Concept))
        g.add((concept, SKOS.prefLabel, Literal(group.replace('_', ' '), lang='en')))
        g.add((claim, DCTERMS.subject, concept))
        record = g.value(claim, PROV.wasDerivedFrom)
        buckets[g.value(record, EX.identifier)][group].append(claim)
    totals = {}
    for group in GROUPS:
        counts = dict(missing=0, single=0, agreement=0, divergent=0, uncomparable=0)
        for identifier in identifiers:
            claims = buckets[identifier][group]
            values = [comparison_value(group, g.value(c, RDF.value)) for c in claims]
            status = ('missing' if not claims else 'uncomparable' if None in values else
                      'single' if len(values)==1 else 'agreement' if len(set(values))==1 else 'divergent')
            counts[status] += 1
            assessment = EX['assessment:'+digest(str(snapshot)+'\n'+str(identifier)+'\n'+group)]
            g.add((assessment, RDF.type, PROV.Entity))
            g.add((assessment, RDF.type, EX.ComparisonAssessment))
            g.add((assessment, EX.identifier, identifier))
            g.add((assessment, EX.inventorySnapshot, snapshot))
            g.add((assessment, DCTERMS.subject, EX['field-category:'+group]))
            g.add((assessment, EX.comparisonStatus, Literal(status)))
            for claim in claims: g.add((assessment, PROV.wasDerivedFrom, claim))
        totals[group] = counts
        for status, count in counts.items():
            metric = EX['metric:'+group+':'+status]
            measurement = EX['measurement:'+digest(str(snapshot)+'\n'+group+'\n'+status)]
            g.add((metric, RDF.type, DQV.Metric))
            g.add((measurement, RDF.type, DQV.QualityMeasurement))
            g.add((measurement, DQV.isMeasurementOf, metric))
            g.add((measurement, DQV.value, Literal(count)))
            for snapshot in g.subjects(EX.window, Literal('inventory')):
                g.add((measurement, DQV.computedOn, snapshot))
    return totals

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
        if key == 'inventory': field_counts, organisation_counts = describe(g, raw, snap)
    for key in WINDOWS:
        counts[key].update(matches=len(sets[key]&sets['inventory']), unmatched=len(sets[key]-sets['inventory']), inventory_without_match=len(sets['inventory']-sets[key]))
    quality = qualify(g)
    return g, {'comparison_counts': quality, 'counts': counts, 'field_claim_counts': field_counts, 'organisation_presence_counts': organisation_counts, 'nested_windows': sets['1h'] <= sets['24h'] <= sets['7d'], 'retrieval_times': {k:v[1] for k,v in snapshots.items()}, 'publication_allowed': False}

def add_confirmed_sensor(graph, record, sensor, evidence):
    """Explicit, externally reviewed identity assertion; never inferred from API fields.

    Caller must verify evidence and permission. Not invoked by the API connector.
    """
    if not all(isinstance(v, URIRef) for v in (record, sensor, evidence)):
        raise ValueError('Record, sensor and evidence must be IRIs')
    if len({record, sensor, evidence}) != 3:
        raise ValueError('Record, sensor and evidence must be distinct')
    if (record, RDF.type, EX.InventoryRecord) not in graph:
        raise ValueError('Unknown inventory record')
    if (evidence, RDF.type, PROV.Entity) not in graph or not list(graph.objects(evidence, DCTERMS.source)):
        raise ValueError('Explicit evidence with source required')
    if any((sensor, RDF.type, kind) in graph for kind in (EX.InventoryRecord, EX.SourceIdentifier, EX.SourceEvidence, PROV.Entity)):
        raise ValueError('Sensor must not reuse a source evidence identity')
    assertion = EX['sensor-confirmation:'+digest(json.dumps([str(record), str(sensor), str(evidence)]))]
    graph.bind('sosa', SOSA)
    graph.add((sensor, RDF.type, SOSA.Sensor))
    graph.add((assertion, RDF.type, EX.SensorConfirmation))
    graph.add((assertion, RDF.type, PROV.Entity))
    graph.add((assertion, EX.confirmedSensor, sensor))
    graph.add((assertion, EX.confirmedRecord, record))
    graph.add((assertion, PROV.wasDerivedFrom, evidence))
    return assertion


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True); mode.add_argument('--input', type=Path); mode.add_argument('--live', action='store_true')
    p.add_argument('--output', type=Path, required=True); args = p.parse_args()
    if args.live: p.error('Live collection disabled pending provider access confirmation')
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
