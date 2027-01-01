"""T14.7c: bounded documentary mapping, not operational validation."""
import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, OWL, DCTERMS

ROOT = Path(__file__).resolve().parent
X = Namespace('https://example.org/oake/audit167/chelmsford/')
S = Namespace('http://www.w3.org/ns/sosa/')
P = Namespace('http://www.w3.org/ns/prov#')
SOURCE = URIRef('https://chelmsfordskies.co.uk/about/')
PARTS = ('identity','history','environment','software','networks','infrastructure-control')
EVIDENCE = {X.observatory:('CS-093',), X.cameraHolder:('CS-097',),
    X.radiationShield:('CS-100',), X.mastProject:('CS-101',),
    X.mapSupportContribution:('CS-096',), X.dewPolicy:('CS-098','CS-099'),
    X.daylightRule:('CS-098',), X.duskRule:('CS-099',)}
LINKS = {(X.station,X.reportedInfrastructure,X.observatory),
    (X.mk2Record,X.recordsComponent,X.cameraHolder),
    (X.outdoorProbe,X.reportedProtection,X.radiationShield),
    (X.station,X.reportedProject,X.mastProject),
    (X.mapSupportContribution,P.wasAssociatedWith,X.operator),
    (X.mapSupportContribution,X.reportedCollaborator,X.allskyTeam),
    (X.mapSupportContribution,X.concernsSoftware,X.indiFork),
    (X.mapSupportContribution,X.concernsNetwork,X.allskyTeamMapNetwork),
    (X.controllers,X.reportedControlPolicy,X.dewPolicy),
    (X.dewPolicy,X.hasReportedRule,X.daylightRule),
    (X.dewPolicy,X.hasReportedRule,X.duskRule),
    (X.dewPolicy,RDF.type,P.Plan),(X.dewPolicy,RDF.type,S.Procedure),
    (X.mapSupportContribution,RDF.type,P.Activity),
    (X.mastProject,X.reportedStatus,Literal('in development'))}

def check(ok,msg):
    if not ok: raise AssertionError(msg)

def validate(g):
    check(LINKS <= set(g),'Missing mapping')
    for node, ids in EVIDENCE.items():
        check(set(g.objects(node,X.evidence)) == {Literal(i) for i in ids},'Evidence mismatch')
        check((node,DCTERMS.source,SOURCE) in g,'Missing source')
    check(set(g.objects(X.dewPolicy,X.hasReportedRule)) == {X.daylightRule,X.duskRule},'Unexpected rule')
    check((X.mastProject,RDF.type,S.Platform) not in g,'Project treated as existing platform')
    check((X.mastProject,RDF.type,S.Deployment) not in g,'Invented deployment')
    check(not any(a!=b and (str(a).startswith(str(X)) or str(b).startswith(str(X))) for a,b in g.subject_objects(OWL.sameAs)),'Unexpected identity merge')
    for node in EVIDENCE:
        for cls in (S.Actuation,S.Observation):
            check((node,RDF.type,cls) not in g,'Invented execution')
        for prop in (S.hasResult,S.hasSimpleResult,S.resultTime,P.startedAtTime,P.endedAtTime):
            check(not any(g.objects(node,prop)),'Invented result or time')
    check(not any(g.objects(X.mapSupportContribution,P.generated)),'Unverified generated release')

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--explicit-only',action='store_true'); args=parser.parse_args()
    g=Graph()
    for part in PARTS: g.parse(ROOT/f'chelmsford-skies-{part}.ttl')
    with (ROOT/'chelmsford-skies-inventory.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    for eid in {i for ids in EVIDENCE.values() for i in ids}:
        check(sum(r['id']==eid and r['source_locator']==str(SOURCE) for r in rows)==1,'Inventory '+eid)
    validate(g)
    print('Explicit mapping and inventory: PASS (7 evidence IDs)')
    mutations=[('remove',(X.outdoorProbe,X.reportedProtection,X.radiationShield)),
        ('remove',(X.daylightRule,DCTERMS.source,SOURCE)),
        ('add',(X.mastProject,RDF.type,S.Platform)),
        ('add',(X.mastProject,OWL.sameAs,X.newMast)),
        ('add',(X.dewPolicy,RDF.type,S.Actuation)),
        ('add',(X.duskRule,S.hasSimpleResult,Literal(75))),
        ('add',(X.mapSupportContribution,P.generated,X.fakeRelease)),
        ('add',(X.mapSupportContribution,P.startedAtTime,Literal('2026')))]
    for action,t in mutations:
        trial=g+Graph(); getattr(trial,action)(t)
        try: validate(trial)
        except AssertionError: continue
        raise AssertionError('Undetected mutation '+str(t))
    print('Negative controls: 8/8 PASS')
    if args.explicit_only: print('OWL-RL NOT RUN (--explicit-only)'); return
    from owlrl import OWLRL_Semantics
    ref=ROOT/'reference-ontologies'
    modules=sorted((ref/'sosa-ssn-2023').glob('*.ttl'))
    digest=sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in modules).encode()).hexdigest()
    check(len(modules)==12 and digest=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43','SOSA/SSN pin')
    manifest=json.loads((ref/'manifest.json').read_text(encoding='utf-8'))
    for entry in manifest['ontologies']:
        if entry['filename'] in ('prov-o.ttl','saref.ttl'):
            path=ref/entry['filename']; check(sha256(path.read_bytes()).hexdigest()==entry['sha256'],'Reference pin'); modules.append(path)
    for path in modules+[ROOT.parents[2]/'ontology'/'oake.ttl']: g.parse(path)
    engine=OWLRL_Semantics(g,False,False,False); engine.closure()
    check(not engine.error_messages,str(engine.error_messages)); validate(g)
    print('OWL-RL: PASS; T14.7c PASS')

if __name__=='__main__': main()
