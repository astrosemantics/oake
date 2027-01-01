"""K04.2 bounded hardware checks; run with pinned local reference corpus."""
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
SC = Namespace('https://schema.org/')
def check(ok, msg):
    if not ok: raise AssertionError(msg)
def validate(g):
    check(set(g.objects(E.system,D.hasPart)) == {E.camera,E.lens,E.computer,E.enclosure,E.heater}, 'system parts')
    check(set(g.objects(E.camera,SC.model)) == {E.cameraModel} and set(g.objects(E.computer,SC.model)) == {E.computerModel}, 'model identity')
    check(set(g.objects(E.lens,E.focalLengthMillimetres)) == {Literal('2.5',datatype=Namespace('http://www.w3.org/2001/XMLSchema#').decimal)}, 'focal length')
    check(set(g.objects(E.lens,E.fNumber)) == {Literal('1.2',datatype=Namespace('http://www.w3.org/2001/XMLSchema#').decimal)}, 'f-number')
    check(set(g.subject_objects(E.reportedSupport)) == {(E.system,E.allskyMast),(E.tess,E.tessMast)}, 'separate supports')
    check(set(g.objects(E.sharedSupport,D.hasPart)) == {E.allskyMast,E.tessMast}, 'shared infrastructure')
    check(set(g.objects(E.adapter,P.wasGeneratedBy)) == {E.printing} and set(g.objects(E.printing,P.used)) == {E.adapterDesign} and set(g.objects(E.adapterDesign,P.wasGeneratedBy)) == {E.designing}, 'fabrication chain')
    check(all(set(g.objects(a,P.wasAssociatedWith)) == {E.contributor} for a in (E.designing,E.printing)), 'fabrication attribution')
    check(set(g.objects(E.contributor,Namespace('http://www.w3.org/ns/org#').memberOf)) == {E.club}, 'contributor membership')
    check(not any((x,RDF.type,S.System) in g for x in (E.allskyMast,E.tessMast,E.sharedSupport)), 'platform conflation')
    check(not any(s!=o and (str(s).startswith(str(E)) or str(o).startswith(str(E))) for s,o in g.subject_objects(OWL.sameAs)), 'identity merge')
    check(not any((s,p,o) for s,p,o in g if str(s).startswith(str(E)) and p in (E.mastDiameter,E.azimuth,E.heaterPower,S.deployedOnPlatform)), 'unsupported hardware assertions')
    check(set(g.objects(E.colocationReport,E.reportedInterference)) == {Literal('No mutual optical interference reported')}, 'interference scope')
def main():
    g=Graph().parse(ROOT/'kersaint-plabennec-hardware.ttl',format='turtle')
    with (ROOT/'kersaint-plabennec-inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows={r['id']:r for r in csv.DictReader(f)}
    ids={str(o) for o in g.objects(None,E.evidence)}
    check(ids <= rows.keys() and all(rows[i]['evidence_status'] in ('operator-confirmed','baseline-reported') for i in ids),'evidence links')
    validate(g); print(f'Explicit graph PASS: {len(g)} triples; {len(ids)} evidence IDs')
    cases=[(E.system,D.hasPart,E.tess),(E.camera,SC.model,E.camera),(E.lens,E.focalLengthMillimetres,Literal(1.85)),(E.tess,E.reportedSupport,E.allskyMast),(E.sharedSupport,D.hasPart,E.system),(E.printing,P.used,E.adapter),(E.printing,P.wasAssociatedWith,E.operator),(E.allskyMast,RDF.type,S.System),(E.allskyMast,OWL.sameAs,E.tessMast),(E.heater,E.heaterPower,Literal(10)),(E.allskyMast,E.azimuth,Literal(81)),(E.colocationReport,E.reportedInterference,Literal('No interference possible'))]
    for triple in cases:
        trial=g+Graph(); trial.add(triple)
        try: validate(trial)
        except AssertionError: continue
        raise AssertionError(f'Missed mutation {triple}')
    print(f'Negative controls: {len(cases)}/{len(cases)} PASS')
    history=run_path(str(ROOT/'test_kersaint_history.py')); identity=run_path(str(ROOT/'test_kersaint_identity.py'))
    combined=g+Graph().parse(ROOT/'kersaint-plabennec-history.ttl',format='turtle')+Graph().parse(ROOT/'kersaint-plabennec-identity.ttl',format='turtle')
    validate(combined); history['validate'](combined); identity['validate'](combined)
    print(f'K03 + K04.1 integration PASS: {len(combined)} distinct triples')
    if '--explicit-only' in sys.argv: return
    prior=run_path(str(ROOT/'test_kersaint_baseline.py')); files=sorted(prior['REF'].glob('*.ttl'))
    check(len(files)==12 and sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43','reference hash')
    core=ROOT.parents[2]/'ontology'/'oake.ttl'
    check(sha256(core.read_bytes()).hexdigest()=='9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd','core hash')
    combined+=prior['load'](files+[core]); errors=prior['closure'](combined)
    check(not errors,str(errors)); validate(combined); history['validate'](combined); identity['validate'](combined)
    print('OWL-RL PASS: OAKE + pinned SOSA/SSN 2023; external PROV, TIME, Schema.org and DCTERMS schemas not loaded')
if __name__=='__main__': main()
