"""T14.6e: isolated mutations of explicit documentary data; no source edits."""
from rdflib import Graph, Namespace, Literal, RDF
from rdflib.namespace import DCTERMS
from pyshacl import validate
from test_chelmsford_shacl import ROOT, EX, SH, PARTS, PROFILES

PROV = Namespace('http://www.w3.org/ns/prov#')
SOSA = Namespace('http://www.w3.org/ns/sosa/')
PS = Namespace('https://example.org/oake/audit167/shapes/')
SCHEMA = Namespace('https://schema.org/')

def main():
    data = Graph()
    for part in PARTS:
        data.parse(ROOT / f'chelmsford-skies-{part}.ttl', format='turtle')
    assert len(data) == 565
    profiles = {n: Graph().parse(ROOT / f'{n}.ttl', format='turtle') for n in PROFILES}
    existing = Graph().parse(ROOT.parents[2] / 'shapes/allsky-documentary.ttl', format='turtle')
    node = Namespace('https://w3id.org/astrosemantics/oake/examples/allsky/').NoPreciseLocationShape
    privacy = Graph()
    for t in existing.triples((node, None, None)):
        privacy.add(t)
        if t[1] == SH.property:
            for detail in existing.triples((t[2], None, None)):
                privacy.add(detail)
    profiles['existing-privacy'] = privacy
    shapes = Graph()
    for g in profiles.values():
        shapes += g
    def check(g):
        return validate(g, shacl_graph=shapes, inference='none')
    assert check(data)[0], 'Baseline failed'
    evidence = sorted(set(data.objects(None, EX.evidenceRecord)), key=str)[0]
    review = next(data.subjects(EX.reviewStatus, None))
    product = next(data.objects(None, EX.productEntry))
    media = next(data.subjects(EX.reportedSha256, None))
    cases = [
        ('missing evidence source', evidence, PROV.wasDerivedFrom, None, SH.MinCountConstraintComponent),
        ('missing evidence identifier', evidence, DCTERMS.identifier, None, SH.MinCountConstraintComponent),
        ('missing historical state', EX.mk1Record, EX.describesState, None, SH.MinCountConstraintComponent),
        ('missing state system', EX.mk1State, PROV.specializationOf, None, SH.MinCountConstraintComponent),
        ('broken station continuity', EX.mk1Record, EX.atStation, EX.otherStation, SH.HasValueConstraintComponent),
        ('precise coordinates', EX.station, SCHEMA.latitude, Literal(51.0), SH.MaxCountConstraintComponent),
        ('incorrect review status', review, EX.reviewStatus, Literal('invalid'), SH.HasValueConstraintComponent),
        ('invalid product status', product, EX.status, Literal('invalid'), SH.InConstraintComponent),
        ('invalid reported hash', media, EX.reportedSha256, Literal('bad'), SH.PatternConstraintComponent),
    ]
    for name, focus, path, value, component in cases:
        g = Graph(); g += data
        g.remove((focus, path, None))
        if value is not None:
            g.add((focus, path, value))
        assert set(g) != set(data), name
        conforms, report, message = check(g)
        assert not conforms, name
        assert any((r, SH.focusNode, focus) in report and (r, SH.resultPath, path) in report and (r, SH.sourceConstraintComponent, component) in report for r in report.subjects(RDF.type, SH.ValidationResult)), f'{name}: {message}'
        print(f'Negative PASS: {name}')
    for name, focus, path in [('unknown support', EX.mk2Record, EX.recordsSupport), ('unknown reported hash', media, EX.reportedSha256)]:
        g = Graph(); g += data
        assert list(g.objects(focus, path)), name
        g.remove((focus, path, None))
        assert check(g)[0], name
        print(f'Positive PASS: {name}')
    assert len(data) == 565 and check(data)[0]
    print('T14.6e PASS. 9 negative and 2 positive controls; explicit graph only.')

if __name__ == '__main__':
    main()
