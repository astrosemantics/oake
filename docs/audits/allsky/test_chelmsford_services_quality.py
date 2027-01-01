"""T14.7d: bounded documentary mapping; no live service or quality calculation."""
import argparse
import csv
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, DCTERMS, OWL
from test_chelmsford_networks import ROOT, X, require
D = Namespace('http://www.w3.org/ns/dcat#')
Q = Namespace('http://www.w3.org/ns/dqv#')
P = Namespace('http://www.w3.org/ns/prov#')
URL = URIRef('https://chelmsfordskies.co.uk/api/nightly/night/2026-12-29')
SERIES = {'starCounts':147,'dewSpread':1384,'heaterCommand':1384}

def valid(g):
    expected = [(X.nightlyMetadataDataset,RDF.type,D.Dataset),(X.nightlyMetadataJSON,RDF.type,D.Distribution),(X.nightlyAPI,RDF.type,D.DataService),(X.nightlyMetadataDataset,D.distribution,X.nightlyMetadataJSON),(X.nightlyMetadataJSON,D.accessService,X.nightlyAPI),(X.nightlyAPI,D.servesDataset,X.nightlyMetadataDataset),(X.nightlyAPI,D.endpointURL,URL),(X.nightlyMetadataJSON,D.accessURL,URL),(X.reportedPlottedCoverage,RDF.type,Q.Metric)]
    if not all(t in g for t in expected): return False
    if set(g.subjects(RDF.type,Q.QualityMeasurement)) != {X[k+'-coverage'] for k in SERIES}: return False
    for k,n in SERIES.items():
        s,m = X[k+'-20270101'],X[k+'-coverage']
        for p,o in [(Q.computedOn,s),(Q.isMeasurementOf,X.reportedPlottedCoverage),(Q.value,Literal(99)),(P.wasDerivedFrom,X.dashboardSnapshot)]:
            if set(g.objects(m,p)) != {o}: return False
        if (s,RDF.type,D.Dataset) not in g or set(g.objects(s,X.reportedSampleCount)) != {Literal(n)}: return False
        if any(g.objects(s,D.distribution)): return False
    for node in [X.nightlyMetadataDataset,X.nightlyMetadataJSON,X.nightlyAPI,*[X[k+'-20270101'] for k in SERIES]]:
        if any(g.objects(node,DCTERMS.license)) or any(g.objects(node,D.downloadURL)): return False
    for p,n in [(X.reportedFrameCount,2830),(X.reportedMoonModeCount,1018),(X.reportedExcludedCount,0)]:
        if set(g.objects(X.dashboardSnapshot,p)) != {Literal(n)}: return False
    return not any(a!=b and (str(a).startswith(str(X)) or str(b).startswith(str(X))) for a,b in g.subject_objects(OWL.sameAs))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--explicit-only',action='store_true'); args=ap.parse_args()
    data=Graph().parse(ROOT/'chelmsford-skies-services-quality.ttl')
    with (ROOT/'chelmsford-skies-inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows={r['id']:r for r in csv.DictReader(f)}
    ids={str(v) for v in data.objects(None,X.evidence)}
    require(ids=={'CS-075','CS-102','CS-105','CS-106','CS-107','CS-108','CS-109'} and ids<=rows.keys(),'Evidence IDs')
    require(valid(data),'Explicit mapping')
    print(f'Explicit mapping and inventory: PASS ({len(ids)} evidence IDs; {len(data)} triples)')
    mutations=[(X.nightlyAPI,D.endpointURL,None),(X['starCounts-coverage'],Q.value,Literal(100)),(X['dewSpread-coverage'],Q.computedOn,X.station),(X['heaterCommand-coverage'],P.wasDerivedFrom,None),(X['starCounts-20270101'],X.reportedSampleCount,Literal(1384)),(X.nightlyMetadataJSON,D.downloadURL,URL),(X.nightlyMetadataDataset,DCTERMS.license,URIRef('urn:unknown-license')),(X.dashboardSnapshot,X.reportedFrameCount,Literal(3000))]
    for s,p,o in mutations:
        trial=data+Graph(); trial.remove((s,p,None))
        if o is not None: trial.add((s,p,o))
        require(not valid(trial),'Undetected mutation '+str(p))
    print('Negative controls: 8/8 PASS')
    if args.explicit_only: print('OWL-RL NOT RUN (--explicit-only)'); return
    from owlrl import OWLRL_Semantics
    from hashlib import sha256
    paths=sorted((ROOT/'reference-ontologies'/'sosa-ssn-2023').glob('*.ttl'))
    require(len(paths)==12 and sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in paths).encode()).hexdigest()=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43','Pinned SOSA/SSN corpus')
    g=Graph()
    for path in paths: g.parse(path)
    g.parse(ROOT.parents[2]/'ontology'/'oake.ttl')
    g+=data
    engine=OWLRL_Semantics(g,False,False,False); engine.closure()
    require(not engine.error_messages,str(engine.error_messages)); require(valid(g),'Inferred mapping')
    print('OWL-RL: PASS (OAKE + SOSA/SSN; DCAT/DQV schemas not loaded); T14.7d PASS')
if __name__=='__main__': main()
