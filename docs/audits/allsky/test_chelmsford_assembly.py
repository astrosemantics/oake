"""T14.6a: explicit graph assembly; no external inference or publication."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF, URIRef
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parent
EX = Namespace('https://example.org/oake/audit167/chelmsford/')
PROV = Namespace('http://www.w3.org/ns/prov#')
PARTS = ('identity', 'history', 'environment', 'software', 'nightly')
# Controlled tokens, not independently described equipment instances.
TOKENS = {EX[x] for x in ('dewControl', 'environmentalMonitoring', 'exposure',
                          'gain', 'imageAcquisition', 'recording', 'remoteViewing')}


def issues(g):
    errors = []
    def require(condition, label):
        if not condition:
            errors.append(label)
    require(set(g.subjects(RDF.type, EX.ObservingStation)) == {EX.station}, 'station identity')
    require(set(g.subjects(RDF.type, EX.ConfigurationRecord)) == {EX.mk1Record, EX.mk2Record}, 'record identities')
    for record, state, camera in ((EX.mk1Record, EX.mk1State, EX.mono), (EX.mk2Record, EX.mk2State, EX.colour)):
        for p, expected in ((EX.atStation, EX.station), (EX.describesSystem, EX.system), (EX.describesState, state), (EX.recordsCamera, camera)):
            require(set(g.objects(record, p)) == {expected}, f'{record} {p}')
        require(set(g.objects(state, PROV.specializationOf)) == {EX.system}, 'state continuity')
    require(set(g.objects(EX.mk1State, EX.usesSoftware)) == {EX.ezInstall, EX.blueInstall}, 'historical software')
    require(set(g.objects(EX.mk2State, EX.usesSoftware)) == {EX.indiInstall}, 'current software')
    require(set(g.objects(EX.thrInstall, EX.integratesSensor)) == {EX.outdoorProbe, EX.rainDetector}, 'telemetry links')
    require(set(g.objects(EX.environmentReport, EX.about)) == {EX.station}, 'environment station')
    reports = set(g.subjects(EX.productEntry, None))
    require(len(reports) == 1 and all(set(g.objects(r, EX.about)) == {EX.station} for r in reports), 'nightly station')
    for s,p,o in g:
        if p != RDF.type and isinstance(o, URIRef) and str(o).startswith(str(EX)) and o not in TOKENS:
            require(any(g.triples((o,None,None))), f'unresolved local resource: {o}')
    return errors


def main():
    graphs = [Graph().parse(ROOT / f'chelmsford-skies-{part}.ttl', format='turtle') for part in PARTS]
    merged = Graph()
    for part, graph in zip(PARTS, graphs):
        print(f'{part}: {len(graph)} triples')
        merged += graph
    assert all(set(graph) <= set(merged) for graph in graphs)
    assert isomorphic(merged, Graph().parse(data=merged.serialize(format='turtle'), format='turtle'))
    assert not issues(merged), issues(merged)
    print(f'Union: {len(merged)} triples; duplicate occurrences: {sum(map(len, graphs))-len(merged)}; round-trip PASS')
    # Mutations must be detected independently; original graph stays intact.
    mutations = [
        lambda g: g.add((EX.extraStation, RDF.type, EX.ObservingStation)),
        lambda g: g.add((EX.mk1Record, EX.describesSystem, EX.colour)),
        lambda g: g.remove((EX.mk2State, PROV.specializationOf, EX.system)),
        lambda g: g.remove((EX.mk1State, EX.usesSoftware, EX.ezInstall)),
        lambda g: g.remove((EX.outdoorProbe, None, None)),
        lambda g: g.add((EX.mk2Record, EX.recordsSupport, EX.missingMast)),
        lambda g: g.remove((EX.environmentReport, EX.about, EX.station)),
        lambda g: g.remove((None, EX.productEntry, None)),
    ]
    for i, mutate in enumerate(mutations, 1):
        copy = Graph(); copy += merged; mutate(copy)
        assert issues(copy), f'negative control {i} escaped'
    print(f'Negative controls: {len(mutations)}/{len(mutations)}')
    print('T14.6a PASS. Explicit assembly only; vocabulary tokens exempted; no global consistency claim.')


if __name__ == '__main__':
    main()
