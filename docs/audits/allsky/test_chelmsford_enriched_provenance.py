"""T14.7e.5: inventory-linked documentary extension, not factual certification."""
from test_chelmsford_provenance import ROOT, EX, J, load, check
from rdflib import Graph, URIRef, Literal, RDF
from rdflib.namespace import DCTERMS as DCT, PROV

PARTS = ('networks', 'infrastructure-control', 'services-quality')
PATH = ROOT / 'chelmsford-skies-enriched-provenance.ttl'

def build(data, rows):
    out = Graph()
    for prefix, ns in [('ex', EX), ('prov', PROV), ('dct', DCT)]: out.bind(prefix, ns)
    for subject, identifier in set(data.subject_objects(EX.evidence)):
        row = rows[str(identifier)]
        code = row['source_code']
        assert code in ('P2', 'W1', 'W2')
        assert row['evidence_status'] == {'P2':'operator-confirmed','W1':'website-excerpt-supplied','W2':'screenshot-supplied'}[code]
        source = URIRef(row['source_locator']) if code != 'W2' else EX.dashboardSnapshot
        record = EX['evidence/'+str(identifier)]
        for triple in [(subject, EX.evidenceRecord, record), (record,RDF.type,PROV.Entity), (record,DCT.identifier,identifier), (record,PROV.wasDerivedFrom,source), (source,RDF.type,PROV.Entity)]: out.add(triple)
        if code != 'P2': out.add((record,EX.evidenceStatus,Literal(row['evidence_status'])))
    out.add((EX.station,EX.reviewStatus,Literal('pending-operator-review')))
    return out

def verify(data, rows, actual):
    assert set(actual) == set(build(data,rows)), 'Missing or unexpected documentary statements'

def main():
    import sys
    base, rows = load()
    old = Graph().parse(ROOT/'chelmsford-skies-provenance.ttl'); check(base,rows,old)
    data = Graph()
    for part in PARTS: data.parse(ROOT/f'chelmsford-skies-{part}.ttl')
    if '--generate' in sys.argv: build(data,rows).serialize(PATH,format='turtle')
    actual = Graph().parse(PATH); verify(data,rows,actual)
    union = base + old + data + actual
    for s,i in data.subject_objects(EX.evidence):
        assert (s,EX.evidenceRecord,EX['evidence/'+str(i)]) in union
    cases=[]
    for p in (EX.evidenceRecord,PROV.wasDerivedFrom,DCT.identifier,EX.evidenceStatus,EX.reviewStatus):
        bad=Graph()+actual; bad.remove(next(bad.triples((None,p,None)))); cases.append(bad)
    for t in [(EX.station,PROV.wasAttributedTo,EX.operator),(EX.station,EX.reviewStatus,Literal('approved')),(EX.station,EX.evidenceRecord,EX['evidence/CS-999'])]:
        bad=Graph()+actual; bad.add(t); cases.append(bad)
    for bad in cases:
        try: verify(data,rows,bad)
        except AssertionError: continue
        raise AssertionError('Negative control accepted')
    print(f'New evidence links: {len(set(data.subject_objects(EX.evidence)))}; overlay: {len(actual)} triples; union: {len(union)} triples')
    print('Negative controls: 8/8 PASS; historical provenance PASS')
    print('Documentary provenance PASS; operator review pending')
if __name__=='__main__': main()
