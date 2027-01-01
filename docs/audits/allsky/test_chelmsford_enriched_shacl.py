"""T14.7e.4: case-specific SHACL, explicit and P2 closure; no publication approval."""
from rdflib import Graph, Namespace, RDF, Literal
from pyshacl import validate
from owlrl import OWLRL_Semantics
from test_chelmsford_dcat_dqv_profiles import ROOT, prepare, STAGES

EX = Namespace('https://example.org/oake/audit167/chelmsford/')
O = Namespace('https://w3id.org/astrosemantics/oake/')
S = Namespace('http://www.w3.org/ns/sosa/')
D = Namespace('http://www.w3.org/ns/dcat#')
Q = Namespace('http://www.w3.org/ns/dqv#')
SH = Namespace('http://www.w3.org/ns/shacl#')

def check(g, shapes, expected, label, focus=None):
    conforms, report, message = validate(g, shacl_graph=shapes, inference='none', meta_shacl=True)
    assert conforms == expected, f'{label}: {message}'
    if focus is not None:
        assert (None, SH.focusNode, focus) in report, f'{label}: wrong focus node'
    print(f'{label}: PASS')

def main():
    base, extra, data = prepare()
    assert len(data) == 706
    shapes = Graph().parse(ROOT / 'chelmsford-enriched-shapes.ttl', format='turtle')
    historical = [Graph().parse(ROOT / f'{n}.ttl', format='turtle') for n in ('allsky-profile-shapes','chelmsford-skies-shapes')]
    check(data, shapes, True, 'Explicit enriched')
    for i, h in enumerate(historical): check(data, h, True, f'Explicit historical {i+1}')
    # Provenance overlay predates the new evidence IDs; tested separately in T14.7e.5.
    cases = [
        ('missing participant', EX.indiMapListing, O.participatingEntity, None, False),
        ('missing network', EX.allskyTeamMapListing, O.inObservingNetwork, None, False),
        ('project as platform', EX.mastProject, RDF.type, S.Platform, True),
        ('policy as actuation', EX.dewPolicy, RDF.type, S.Actuation, True),
        ('missing distribution', EX.nightlyMetadataDataset, D.distribution, None, False),
        ('missing endpoint', EX.nightlyAPI, D.endpointURL, None, False),
        ('missing metric', EX['starCounts-coverage'], Q.isMeasurementOf, None, False),
        ('invalid percentage', EX['dewSpread-coverage'], Q.value, Literal(101), True),
        ('quality as astronomical observation', EX['heaterCommand-coverage'], RDF.type, S.Observation, True),
    ]
    for label, node, pred, obj, add in cases:
        g = data + Graph()
        if add: g.add((node,pred,obj))
        else: g.remove((node,pred,None))
        check(g, shapes, False, label, node)
    # Unknown license and project completion date remain allowed by the profile.
    check(data, shapes, True, 'Unknown optional details permitted')
    for stage in STAGES[:3]:
        for name in stage: base += extra[name]
    combined = base + data
    engine = OWLRL_Semantics(combined, False, False, False)
    engine.closure()
    assert not engine.error_messages, engine.error_messages
    assert len(combined) == 29492, len(combined)
    check(combined, shapes, True, 'P2 enriched')
    for i,h in enumerate(historical): check(combined,h,True,f'P2 historical {i+1}')
    print('T14.7e.4 PASS (9 explicit negative controls; provenance/privacy pending)')

if __name__ == '__main__': main()
