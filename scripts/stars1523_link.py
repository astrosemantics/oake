"""Offline, explicitly reviewed pilot linkage; never publishes or changes source graphs."""
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, Literal, RDF
from rdflib.namespace import DCTERMS, PROV
from scripts.stars4all_connector import EX, SOSA, build, add_confirmed_sensor, WINDOWS

P = Namespace('urn:oake:pilot:stars1523:')


def link(network, pilot):
    """Return a new union graph and one qualified link; fail closed on ambiguity."""
    if (P.sensor, RDF.type, SOSA.Sensor) not in pilot or set(pilot.objects(P.sensor, DCTERMS.identifier)) != {Literal('stars1523')}:
        raise ValueError('Expected reviewed stars1523 pilot sensor')
    if (P['local-settings'], RDF.type, PROV.Entity) not in pilot or (P.sensor, PROV.wasDerivedFrom, P['local-settings']) not in pilot:
        raise ValueError('Missing pilot evidence')
    identifiers = {i for i in network.subjects(DCTERMS.identifier, Literal('stars1523')) if (i, RDF.type, EX.SourceIdentifier) in network}
    records = {r for i in identifiers for r in network.subjects(EX.identifier, i) if (r, RDF.type, EX.InventoryRecord) in network}
    if len(identifiers) != 1 or len(records) != 1:
        raise ValueError('Expected exactly one matching inventory record')
    merged = network + pilot
    evidence = P['reviewed-link-evidence']
    merged.add((evidence, RDF.type, PROV.Entity))
    merged.add((evidence, DCTERMS.source, P['local-settings']))
    merged.add((evidence, PROV.wasDerivedFrom, P['owner-report']))
    assertion = add_confirmed_sensor(merged, next(iter(records)), P.sensor, evidence)
    return merged, assertion


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    snapshots = {k: ((args.input / ('stars4all-photometers.json' if k == 'inventory' else f'stars4all-emitting-{k}.json')).read_bytes(), None) for k in ('inventory', *WINDOWS)}
    network, metrics = build(snapshots)
    pilot = Graph().parse(root / 'examples/stars1523-real-pilot.ttl')
    merged, assertion = link(network, pilot)
    from pyshacl import validate
    conforms, _, report = validate(merged, shacl_graph=str(root / 'shapes/stars4all-prototype.ttl'))
    if not conforms:
        raise ValueError(report)
    args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
    merged.serialize(args.output / 'linked.ttl', format='turtle')
    metrics.update(linked_sensor=str(P.sensor), confirmation=str(assertion), shacl_conforms=True)
    (args.output / 'metrics.json').write_text(json.dumps(metrics, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
