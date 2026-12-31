"""T14.6b: documentary provenance overlay, not triple-level certification."""
import csv
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, Literal, RDF
from rdflib.namespace import DCTERMS as DCT, PROV

ROOT = Path(__file__).resolve().parent
EX = Namespace('https://example.org/oake/audit167/chelmsford/')
J = Namespace(str(EX)+'night/2026-12-29/main/r179/')
FILES = ('identity','history','environment','software','nightly')

def load():
    g = Graph()
    for name in FILES:
        g.parse(ROOT / f'chelmsford-skies-{name}.ttl')
    with (ROOT/'chelmsford-skies-inventory.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len({r['id'] for r in rows}) == len(rows)
    return g, {r['id']:r for r in rows}

def build(g, rows):
    out = Graph()
    for prefix, ns in [('ex',EX),('prov',PROV),('dct',DCT),('j1',J)]:
        out.bind(prefix,ns)
    refs = set(g.subject_objects(EX.evidence))
    for subject, identifier in refs:
        row = rows[str(identifier)]
        assert row['source_code'] in ('P1','P2','P3') and row['evidence_status']=='operator-confirmed'
        source = URIRef(row['source_locator'])
        assert str(source).startswith('https://github.com/AllskyTeam/allsky/discussions/5828#discussioncomment-')
        record = EX['evidence/'+str(identifier)]
        out.add((subject, EX.evidenceRecord, record))
        out.add((record,RDF.type,PROV.Entity))
        out.add((record,DCT.identifier,identifier))
        out.add((record,PROV.wasDerivedFrom,source))
        out.add((source,RDF.type,PROV.Entity))
    # Inventory rows for the inspected response, not for individual exposures.
    for key,row in rows.items():
        if row['source_code']=='J1':
            assert row['evidence_status']=='sample-observed'
            assert (J.response,DCT.source,URIRef(row['source_locator'])) in g
            record=EX['evidence/'+key]
            out.add((J.report,EX.evidenceRecord,record))
            out.add((record,RDF.type,PROV.Entity))
            out.add((record,DCT.identifier,Literal(key)))
            out.add((record,PROV.wasDerivedFrom,J.response))
    # The report is an audit representation; do not attribute its modelling to the operator.
    out.add((J.report,EX.reviewStatus,Literal('pending-operator-review')))
    return out

def check(g, rows, overlay):
    expected=build(g,rows)
    assert set(overlay)==set(expected), 'Missing or unexpected provenance statements'
    assert not list(overlay.triples((None,PROV.wasAttributedTo,None)))
    assert not list(overlay.triples((None,PROV.wasGeneratedBy,None)))

if __name__=='__main__':
    g,rows=load(); overlay=build(g,rows)
    path=ROOT/'chelmsford-skies-provenance.ttl'
    import sys
    if '--generate' in sys.argv:
        overlay.serialize(path,format='turtle')
    actual=Graph().parse(path); check(g,rows,actual)
    refs=set(g.subject_objects(EX.evidence))
    print(f'Operator evidence links: {len(refs)}; distinct inventory IDs: {len({i for _,i in refs})}')
    print(f'J1 inventory links: {len(list(actual.objects(J.report,EX.evidenceRecord)))}; overlay: {len(actual)} triples')
    tests=[]
    for predicate in (EX.evidenceRecord,PROV.wasDerivedFrom,DCT.identifier,EX.reviewStatus):
        bad=Graph(); bad+=actual; bad.remove(next(bad.triples((None,predicate,None)))); tests.append(bad)
    for triple in [(J.report,PROV.wasAttributedTo,EX.operator),(J.report,PROV.wasGeneratedBy,EX.fakeActivity),(J.report,EX.evidenceRecord,EX['evidence/CS-999'])]:
        bad=Graph(); bad+=actual; bad.add(triple); tests.append(bad)
    for bad in tests:
        try: check(g,rows,bad)
        except AssertionError: continue
        raise AssertionError('Negative control accepted')
    print(f'Negative controls: {len(tests)}/{len(tests)}')
    print('T14.6b PASS. Documentary links only; no triple-level attribution or source re-verification.')
