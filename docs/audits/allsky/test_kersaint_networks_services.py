"""K04.4 bounded network/service checks; external schemas tested later."""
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
def validate(g):
    def exact(s,p,*objects): check(set(g.objects(s,p))==set(objects),str(p))
    for record,entity,network in ((E.allskyListing,E.system,E.allskyMap),(E.tessParticipation,E.tess,E.starsNetwork)):
        check((record,RDF.type,O.NetworkParticipation) in g and (network,RDF.type,O.ObservingNetwork) in g,'network types')
        exact(record,O.participatingEntity,entity); exact(record,O.inObservingNetwork,network)
    exact(E.allskyMap,D.relation,URIRef('https://www.thomasjacquin.com/allsky-map/'))
    exact(E.combinedPage,SC.hasPart,E.allskyPage,E.tessDashboard)
    exact(E.allskyPage,SC.about,E.system); exact(E.tessDashboard,SC.about,E.tess)
    exact(E.tessDashboard,E.reportedDisplayWindowHours,Literal(12))
    exact(E.interfaceReport,E.reportedInterface,E.combinedPage)
    for p,v in ((E.reportedPageCondition,'Accessible but degraded'),(E.reportedMetadataCondition,'Missing'),(E.reportedImageCondition,'Missing or corrupt')): exact(E.interfaceReport,p,Literal(v))
    check(not any((s,ORG.memberOf,o) in g for s in (E.system,E.tess,E.station,E.operator) for o in (E.allskyMap,E.starsNetwork)),'formal membership')
    check(not any(list(g.triples((s,p,None))) for s in (E.combinedPage,E.allskyPage,E.tessDashboard) for p in (SC.url,SC.contentUrl,E.apiEndpoint,E.apiAvailable)), 'endpoint or API overclaim')
    check(not any(list(g.triples((s,E.currentlyOperational,None))) for s in (E.system,E.tess)), 'instrument uptime')
    check(not any(s!=o and (str(s).startswith(str(E)) or str(o).startswith(str(E))) for s,o in g.subject_objects(OWL.sameAs)), 'identity merge')
def main():
    g=Graph().parse(ROOT/'kersaint-plabennec-networks-services.ttl',format='turtle')
    with (ROOT/'kersaint-plabennec-inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows={r['id']:r for r in csv.DictReader(f)}
    ids={str(o) for o in g.objects(None,E.evidence)}
    check(ids=={'KP-034','KP-055','KP-058','KP-059','KP-060','KP-061','KP-079','KP-080','KP-081','KP-082'} and all(rows[i]['evidence_status'] in ('operator-confirmed','screenshot-reported') for i in ids),'evidence')
    validate(g); print(f'Explicit graph PASS: {len(g)} triples; {len(ids)} evidence IDs')
    cases=[(E.allskyListing,O.participatingEntity,E.tess),(E.tessParticipation,O.inObservingNetwork,E.allskyMap),(E.combinedPage,SC.hasPart,E.system),(E.tessDashboard,SC.about,E.system),(E.tessDashboard,E.reportedDisplayWindowHours,Literal(24)),(E.interfaceReport,E.reportedPageCondition,Literal('Unavailable')),(E.system,ORG.memberOf,E.allskyMap),(E.allskyPage,SC.url,URIRef('https://example.invalid/private')),(E.allskyPage,E.apiAvailable,Literal(False)),(E.tess,E.currentlyOperational,Literal(True)),(E.system,OWL.sameAs,E.tess),(E.interfaceReport,E.reportedImageCondition,Literal('Available'))]
    for triple in cases:
        trial=g+Graph(); trial.add(triple)
        try: validate(trial)
        except AssertionError: continue
        raise AssertionError(f'Missed mutation {triple}')
    print(f'Negative controls: {len(cases)}/{len(cases)} PASS')
    validators=[]; combined=g+Graph()
    for name in ('history','identity','hardware','software'):
        validators.append(run_path(str(ROOT/f'test_kersaint_{name}.py'))['validate'])
        combined+=Graph().parse(ROOT/f'kersaint-plabennec-{name}.ttl',format='turtle')
    for v in validators+[validate]: v(combined)
    print(f'K03 + K04.1–K04.3 integration PASS: {len(combined)} distinct triples')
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
