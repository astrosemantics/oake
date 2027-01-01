"""K04.1 bounded identity checks, including integration with K03."""
import csv
import sys
from pathlib import Path
from runpy import run_path
from hashlib import sha256
from rdflib import Graph, Namespace, Literal, RDF, OWL
ROOT = Path(__file__).resolve().parent
E = Namespace('https://example.org/oake/audit167/kersaint/')
S = Namespace('http://www.w3.org/ns/sosa/')
P = Namespace('http://www.w3.org/ns/prov#')
D = Namespace('http://purl.org/dc/terms/')
R = Namespace('http://www.w3.org/2000/01/rdf-schema#')

def check(ok, msg):
    if not ok: raise AssertionError(msg)

def validate(g):
    pairs = {tuple(r) for r in g.query(f'SELECT ?s ?station WHERE {{ ?s <{E.atStation}> ?station }}')}
    check(pairs == {(E.system,E.station),(E.tess,E.station)}, 'station membership')
    check(all((s,RDF.type,S.System) in g for s in (E.system,E.tess)), 'system types')
    check((E.station,RDF.type,E.ObservingStation) in g, 'station type')
    check(not any((E.station,RDF.type,t) in g for t in (S.System,S.Platform)), 'station conflation')
    check(set(g.subject_objects(E.ownedBy)) == {(E.system,E.operator)}, 'ownership scope')
    check(set(g.subject_objects(E.operatedBy)) == {(E.system,E.operator)}, 'operation scope')
    check(set(g.subject_objects(E.affiliatedWith)) == {(E.operator,E.club)}, 'affiliation scope')
    check((E.operator,RDF.type,P.Person) in g and (E.club,RDF.type,P.Organization) in g,'agent types')
    check(set(g.objects(E.station,D.spatial)) == {E.site}, 'site scope')
    check(set(g.objects(E.site,R.label)) == {Literal('Kersaint-Plabennec, Finistère, France')}, 'location label')
    check(set(g.objects(E.tess,D.identifier)) == {Literal('stars1523')}, 'TESS identifier')
    check(not any(s!=o and (str(s).startswith(str(E)) or str(o).startswith(str(E))) for s,o in g.subject_objects(OWL.sameAs)), 'identity merge')
    check(not any(str(p) in ('http://www.opengis.net/ont/geosparql#hasGeometry','http://www.w3.org/2003/01/geo/wgs84_pos#lat','http://www.w3.org/2003/01/geo/wgs84_pos#long') for s,p,o in g if str(s).startswith(str(E))), 'precise location')

def main():
    g=Graph().parse(ROOT/'kersaint-plabennec-identity.ttl',format='turtle')
    with (ROOT/'kersaint-plabennec-inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows={r['id']:r for r in csv.DictReader(f)}
    ids={str(o) for o in g.objects(None,E.evidence)}
    check(ids <= rows.keys() and all(rows[i]['source_locator'] for i in ids),'evidence links')
    validate(g)
    print(f'Explicit graph PASS: {len(g)} triples; {len(ids)} evidence IDs')
    cases=[(E.station,RDF.type,S.Platform),(E.station,RDF.type,S.System),(E.system,OWL.sameAs,E.tess),(E.system,E.ownedBy,E.club),(E.tess,E.ownedBy,E.operator),(E.tess,E.operatedBy,E.operator),(E.tess,E.atStation,E.otherStation),(E.station,D.spatial,E.otherSite),(E.site,Namespace('http://www.opengis.net/ont/geosparql#').hasGeometry,E.geometry)]
    for triple in cases:
        trial=g+Graph(); trial.add(triple)
        try: validate(trial)
        except AssertionError: continue
        raise AssertionError(f'Missed mutation {triple}')
    print(f'Negative controls: {len(cases)}/{len(cases)} PASS')
    history=run_path(str(ROOT/'test_kersaint_history.py'))
    combined=g+Graph().parse(ROOT/'kersaint-plabennec-history.ttl',format='turtle')
    validate(combined); history['validate'](combined)
    print(f'K03 integration PASS: {len(combined)} distinct triples')
    if '--explicit-only' in sys.argv: return
    prior=run_path(str(ROOT/'test_kersaint_baseline.py'))
    files=sorted(prior['REF'].glob('*.ttl'))
    check(len(files)==12 and sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43','reference hash')
    core=ROOT.parents[2]/'ontology'/'oake.ttl'
    check(sha256(core.read_bytes()).hexdigest()=='9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd','core hash')
    combined+=prior['load'](files+[core]); errors=prior['closure'](combined)
    check(not errors,str(errors)); validate(combined); history['validate'](combined)
    print('OWL-RL PASS: OAKE + pinned SOSA/SSN 2023; PROV and TIME schemas not loaded')

if __name__=='__main__': main()
