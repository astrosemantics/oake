"""K05.1 bounded documentary observation checks; external schemas tested later."""
import csv
import sys
from pathlib import Path
from runpy import run_path
from hashlib import sha256
from rdflib import Graph, Namespace, Literal, RDF, OWL, URIRef
ROOT = Path(__file__).resolve().parent
E = Namespace('https://example.org/oake/audit167/kersaint/')
O = Namespace('https://w3id.org/astrosemantics/oake/')
SC = Namespace('https://schema.org/')
D = Namespace('http://purl.org/dc/terms/')
ORG = Namespace('http://www.w3.org/ns/org#')
def check(ok,msg):
    if not ok: raise AssertionError(msg)
S = Namespace('http://www.w3.org/ns/sosa/')
P = Namespace('http://www.w3.org/ns/prov#')
X = Namespace('http://www.w3.org/2001/XMLSchema#')
def validate(g):
    def exact(s,p,*objects): check(set(g.objects(s,p))==set(objects),str(p))
    check((E.novemberObservation,RDF.type,S.Observation) in g,'observation type')
    exact(E.novemberObservation,S.madeBySensor,E.camera)
    exact(E.novemberObservation,S.hasFeatureOfInterest,E.localSky)
    exact(E.novemberObservation,S.observedProperty,E.skyAppearance)
    exact(E.novemberObservation,S.hasResult,E.novemberImage)
    exact(E.novemberObservation,E.documentedBy,E.novemberDisplay)
    exact(E.novemberDisplay,E.about,E.novemberImage)
    exact(E.novemberDisplay,D.date,Literal('2026-11-07',datatype=X.date))
    check((E.novemberImage,RDF.type,SC.ImageObject) in g,'image type')
    check((E.novemberImage,RDF.type,S.Observation) not in g,'image is not observation')
    check((E.novemberDisplay,RDF.type,S.Observation) not in g,'display is not observation')
    for prop in (S.resultTime,S.phenomenonTime): exact(E.novemberObservation,prop)
    for prop in (SC.contentUrl,SC.url,D.license,SC.license): exact(E.novemberImage,prop)
    exact(E.currentImageReport,E.about,E.allskyPage)
    exact(E.currentImageReport,E.currentlyAvailable)
    check(not any(s!=o and (str(s).startswith(str(E)) or str(o).startswith(str(E))) for s,o in g.subject_objects(OWL.sameAs)), 'identity merge')
def main():
    g=Graph().parse(ROOT/'kersaint-plabennec-observations.ttl',format='turtle')
    with (ROOT/'kersaint-plabennec-inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows={r['id']:r for r in csv.DictReader(f)}
    ids={str(o) for o in g.objects(None,E.evidence)}
    check(ids=={'KP-046','KP-047','KP-067','KP-068'} and all(rows[i]['evidence_status'] in ('operator-confirmed','screenshot-reported') for i in ids),'evidence')
    validate(g); print(f'Explicit graph PASS: {len(g)} triples; {len(ids)} evidence IDs')
    cases=[(E.novemberObservation,S.madeBySensor,E.tess),(E.novemberObservation,S.hasResult,E.novemberDisplay),(E.novemberObservation,S.hasFeatureOfInterest,E.tess),(E.novemberObservation,S.observedProperty,E.tess),(E.novemberImage,RDF.type,S.Observation),(E.novemberDisplay,RDF.type,S.Observation),(E.novemberObservation,S.resultTime,Literal('2026-11-07T17:26:08Z',datatype=X.dateTime)),(E.novemberObservation,S.phenomenonTime,E.reportDate),(E.novemberImage,SC.contentUrl,URIRef('https://example.invalid/image.jpg')),(E.novemberImage,D.license,URIRef('https://example.invalid/license')),(E.currentImageReport,E.currentlyAvailable,Literal(True)),(E.novemberImage,OWL.sameAs,E.novemberObservation)]
    for triple in cases:
        trial=g+Graph(); trial.add(triple)
        try: validate(trial)
        except AssertionError: continue
        raise AssertionError(f'Missed mutation {triple}')
    print(f'Negative controls: {len(cases)}/{len(cases)} PASS')
    validators=[]; combined=g+Graph()
    for name in ('history','identity','hardware','software','networks-services'):
        validators.append(run_path(str(ROOT/f'test_kersaint_{name.replace(chr(45),chr(95))}.py'))['validate'])
        combined+=Graph().parse(ROOT/f'kersaint-plabennec-{name}.ttl',format='turtle')
    for v in validators+[validate]: v(combined)
    print(f'K03 + K04.1–K04.4 integration PASS: {len(combined)} distinct triples')
    if '--explicit-only' in sys.argv: return
    prior=run_path(str(ROOT/'test_kersaint_baseline.py')); files=sorted(prior['REF'].glob('*.ttl'))
    check(len(files)==12 and sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43','reference hash')
    core=ROOT.parents[2]/'ontology'/'oake.ttl'
    check(sha256(core.read_bytes()).hexdigest()=='9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd','core hash')
    combined+=prior['load'](files+[core]); errors=prior['closure'](combined)
    check(not errors,str(errors))
    for v in validators+[validate]: v(combined)
    print('OWL-RL PASS: OAKE + pinned SOSA/SSN 2023; external PROV, TIME, Schema.org, ORG and DCTERMS schemas not loaded')
if __name__=='__main__': main()
