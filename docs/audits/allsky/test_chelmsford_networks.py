"""T14.7b: bounded native OAKE mapping and regression checks."""
import csv
from pathlib import Path
from hashlib import sha256
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, OWL, DCTERMS

ROOT = Path(__file__).resolve().parent
X = Namespace('https://example.org/oake/audit167/chelmsford/')
O = Namespace('https://w3id.org/astrosemantics/oake/')
S = Namespace('http://www.w3.org/ns/sosa/')
PAIRS = {X.indiMapListing: (X.indiMapNetwork, 'CS-094'), X.allskyTeamMapListing: (X.allskyTeamMapNetwork, 'CS-095')}
SOURCE = URIRef('https://chelmsfordskies.co.uk/about/')

def require(ok, msg):
    if not ok:
        raise AssertionError(msg)

def valid(g):
    if set(g.subjects(RDF.type, O.NetworkParticipation)) != set(PAIRS):
        return False
    if set(g.subjects(RDF.type, O.ObservingNetwork)) != {n for n, _ in PAIRS.values()}:
        return False
    if set(g.subjects(RDF.type, X.ObservingStation)) != {X.station}:
        return False
    if set(g.objects(X.mk1Record, X.describesSystem)) != {X.system} or set(g.objects(X.mk2Record, X.describesSystem)) != {X.system}:
        return False
    for p, (n, eid) in PAIRS.items():
        if set(g.objects(p, O.participatingEntity)) != {X.station} or set(g.objects(p, O.inObservingNetwork)) != {n}:
            return False
        for node in (p, n):
            if (node, X.evidence, Literal(eid)) not in g or (node, DCTERMS.source, SOURCE) not in g:
                return False
            if any(g.objects(node, O.validDuring)) or any(g.objects(node, O.participationRole)):
                return False
    nodes = set(PAIRS) | {n for n, _ in PAIRS.values()} | {X.station, X.system}
    return not any(a != b and (a in nodes or b in nodes) for a,b in g.subject_objects(OWL.sameAs)) and not any((n,RDF.type,S.Platform) in g or (n,RDF.type,S.System) in g for n in nodes - {X.system})

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--explicit-only', action='store_true')
    args = parser.parse_args()
    data = Graph().parse(ROOT/'chelmsford-skies-identity.ttl') + Graph().parse(ROOT/'chelmsford-skies-networks.ttl')
    with (ROOT/'chelmsford-skies-inventory.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    for eid in ('CS-094','CS-095'):
        require(sum(r[0]==eid and str(SOURCE) in r for r in rows)==1, 'Missing inventory evidence '+eid)
    require(valid(data), 'Explicit mapping')
    print('Explicit mapping and inventory: PASS')
    mutations = [(X.indiMapListing,O.participatingEntity,X.system), (X.indiMapListing,O.inObservingNetwork,X.allskyTeamMapNetwork), (X.indiMapListing,DCTERMS.source,None), (X.indiMapListing,O.validDuring,X.unknownPeriod), (X.indiMapListing,OWL.sameAs,X.allskyTeamMapListing), (X.station,RDF.type,S.Platform)]
    for s,p,o in mutations:
        trial = data + Graph()
        if p != RDF.type:
            trial.remove((s,p,None))
        if o is not None:
            trial.add((s,p,o))
        require(not valid(trial), 'Undetected mutation '+str(p))
    print('Negative controls: 6/6 PASS')
    if args.explicit_only:
        print('OWL-RL NOT RUN (--explicit-only)')
        return
    from owlrl import OWLRL_Semantics
    paths = sorted((ROOT/'reference-ontologies'/'sosa-ssn-2023').glob('*.ttl'))
    digest = sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in paths).encode()).hexdigest()
    require(len(paths)==12 and digest=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43','Check pinned SOSA/SSN corpus')
    g = Graph()
    for path in paths:
        g.parse(path)
    require(len(g)==1993,'Unexpected reference size')
    g.parse(ROOT.parents[2]/'ontology'/'oake.ttl')
    g += data
    engine = OWLRL_Semantics(g,False,False,False)
    engine.closure()
    require(not engine.error_messages,str(engine.error_messages))
    require(valid(g),'Inferred mapping mismatch')
    print('OWL-RL: PASS; T14.7b PASS')

if __name__ == '__main__':
    main()
