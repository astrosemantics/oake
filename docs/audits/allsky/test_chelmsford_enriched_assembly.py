"""T14.7e.3: explicit assembly and bounded P2 cross-graph regression."""
import argparse
from rdflib import Graph, RDF, OWL, Namespace
from rdflib.compare import isomorphic
from test_chelmsford_assembly import issues
from test_chelmsford_dcat_dqv_profiles import ROOT, PARTS, prepare, projection, require
import test_chelmsford_networks as networks
import test_chelmsford_infrastructure_control as infrastructure
import test_chelmsford_services_quality as quality

X = networks.X
S = networks.S
O = networks.O
D, Q = quality.D, quality.Q
QB = Namespace('http://purl.org/linked-data/cube#')
J = Namespace(str(X)+'night/2026-12-29/main/r179/')
from rdflib.namespace import DCTERMS


def validate(g, explicit=True):
    if explicit:
        require(not issues(g), str(issues(g)))
    require(networks.valid(g), 'Network mapping')
    infrastructure.validate(g)
    require(quality.valid(g), 'Service/quality mapping')
    for node, target in [(X.nightlyMetadataDataset,J.report),(X.nightlyMetadataJSON,J.response)]:
        require((node,DCTERMS.relation,target) in g and any(g.triples((target,None,None))), 'Nightly metadata linkage')
    for key in quality.SERIES:
        m, series = X[key+'-coverage'], X[key+'-20270101']
        require((series,X.about,X.station) in g, 'Series station linkage')
        require((m,RDF.type,S.Observation) not in g, 'Quality measurement confused with astronomical observation')
        if not explicit:
            require((series,Q.hasQualityMeasurement,m) in g, 'DQV inverse missing')
            require((m,RDF.type,QB.Observation) in g, 'Data Cube alignment missing')
    if not explicit:
        require((X.nightlyMetadataJSON,D.isDistributionOf,X.nightlyMetadataDataset) in g, 'DCAT inverse missing')
    require(not any(p==OWL.sameAs and s!=o for s,p,o in projection(g)), 'Unexpected identity')


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--explicit-only',action='store_true'); args=parser.parse_args()
    expected=(38,43,65,89,103,227,22,49,70)
    g=Graph(); total=0
    for part,count in zip(PARTS,expected):
        h=Graph().parse(ROOT/f'chelmsford-skies-{part}.ttl',format='turtle')
        require(len(h)==count, 'Unexpected component size: '+part)
        total+=len(h); g+=h; print(f'{part}: {len(h)} triples')
    require(len(g)==total==706,'Union or duplicate mismatch')
    require(isomorphic(g,Graph().parse(data=g.serialize(format='turtle'),format='turtle')),'Round-trip mismatch')
    validate(g)
    print('Explicit assembly: 706 triples; 0 duplicate occurrences; round-trip and cross-graph checks PASS')
    mutations=[('remove',(X.mk2Record,X.describesSystem,X.system)),('remove',(X.indiMapListing,O.participatingEntity,X.station)),('remove',(X.outdoorProbe,X.reportedProtection,X.radiationShield)),('remove',(X.nightlyMetadataDataset,DCTERMS.relation,J.report)),('remove',(X.nightlyMetadataJSON,DCTERMS.relation,J.response)),('remove',(X['starCounts-20270101'],X.about,X.station)),('add',(X['starCounts-coverage'],RDF.type,S.Observation)),('add',(X.station,OWL.sameAs,X.system))]
    for action,t in mutations:
        trial=g+Graph(); getattr(trial,action)(t)
        try: validate(trial)
        except AssertionError: continue
        raise AssertionError('Undetected mutation: '+str(t))
    print('Negative controls: 8/8 PASS')
    if args.explicit_only:
        print('OWL-RL NOT RUN (--explicit-only)'); return
    from owlrl import OWLRL_Semantics
    base,extra,data=prepare(); require(isomorphic(data,g),'Profile input differs from assembly')
    for name in ('dcat.ttl','skos.rdf','dqv.ttl'): base+=extra[name]
    require(len(base)==10621,'P2 reference size mismatch')
    combined=base+g; engine=OWLRL_Semantics(combined,False,False,False); engine.closure()
    require(not engine.error_messages,str(engine.error_messages))
    validate(combined,explicit=False)
    print(f'P2 OWL-RL: {len(combined)} triples; diagnostics 0; cross-graph checks PASS')
    print('T14.7e.3 PASS (bounded checks; not OWL-DL, SHACL or publication validation)')

if __name__=='__main__': main()
