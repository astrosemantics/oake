"""K03 bounded documentary history checks; run from any directory."""
import csv
from pathlib import Path
from runpy import run_path
from rdflib import Graph, Namespace, Literal, RDF, OWL, XSD
ROOT = Path(__file__).resolve().parent
E = Namespace('https://example.org/oake/audit167/kersaint/')
S = Namespace('http://www.w3.org/ns/sosa/')
T = Namespace('http://www.w3.org/2006/time#')
P = Namespace('http://www.w3.org/ns/prov#')
O = Namespace('https://w3id.org/astrosemantics/oake/')

def check(ok, msg):
    if not ok: raise AssertionError(msg)

def validate(g):
    pairs = set(g.query(f'SELECT ?d ?s WHERE {{ ?d <{S.deployedSystem}> ?s }}'))
    check({tuple(r) for r in pairs} == {(d,E.system) for d in (E.indoor,E.window,E.permanent)}, 'deployment identity')
    check(set(g.subject_objects(E.precedes)) == {(E.indoor,E.window),(E.window,E.permanent)}, 'phase order')
    expected = {(E.indoor,E.approximatePeriod,Literal('Summer 2026')),(E.window,E.approximatePeriod,Literal('Summer 2026')),(E.permanent,E.approximateStart,Literal('Late September 2026')),(E.outage,E.approximateStart,Literal('Early December 2026')),(E.mastInstallation,T.hasTime,E.installationMonth),(E.installationMonth,T.inXSDgYearMonth,Literal('2026-02',datatype=XSD.gYearMonth)),(E.softwareUpdate,T.hasTime,E.updateDate),(E.updateDate,T.inXSDDate,Literal('2026-11-02',datatype=XSD.date)),(E.statusReport,T.hasTime,E.reportDate),(E.interfaceReport,T.hasTime,E.reportDate),(E.reportDate,T.inXSDDate,Literal('2027-01-01',datatype=XSD.date))}
    temporal = {(s,p,o) for s,p,o in g if str(s).startswith(str(E)) and (str(p).startswith(str(T)) or p in (E.approximatePeriod,E.approximateStart,O.validDuring,P.startedAtTime,P.endedAtTime,S.startTime,S.endTime))}
    check(temporal == expected,'temporal overclaim')
    check(set(g.objects(E.softwareUpdate,E.reportedVersion)) == {Literal('v2026.10.01')},'version')
    check(not list(g.subjects(RDF.type,E.EquipmentReplacement)), 'replacement unsupported')
    check(set(g.objects(E.causeHypothesis,RDF.type)) >= {E.UnconfirmedHypothesis},'hypothesis')
    check(not list(g.triples((None,E.confirmedCause,None))), 'confirmed cause unsupported')
    check(set(g.objects(E.interfaceReport,E.context)) == {E.tess},'TESS context')
    check(not list(g.triples((None,E.continuousAcquisition,None))), 'uptime unsupported')
    check(not any(s!=o and (str(s).startswith(str(E)) or str(o).startswith(str(E))) for s,o in g.subject_objects(OWL.sameAs)), 'identity merge')

def main():
    g=Graph().parse(ROOT/'kersaint-plabennec-history.ttl',format='turtle')
    with (ROOT/'kersaint-plabennec-inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows={r['id']:r for r in csv.DictReader(f)}
    ids={str(o) for o in g.objects(None,E.evidence)}
    check(ids <= rows.keys() and all(rows[i]['source_locator'] for i in ids),'evidence links')
    for i,value in {'KP-025':'February 2026, concomitant with TESS-W installation','KP-026':'Summer 2026','KP-027':'Summer 2026','KP-029':'Late September 2026','KP-038':'v2026.10.01','KP-039':'2 November 2026','KP-063':'Early December 2026','KP-064':'Still unavailable on 1 January 2027','KP-066':'Camera-to-Pi connection issue; diagnosis unconfirmed'}.items(): check(rows[i]['value']==value,i)
    validate(g)
    print(f'Explicit graph PASS: {len(g)} triples; {len(ids)} evidence IDs')
    cases=[(E.window,S.deployedSystem,E.tess),(E.window,E.precedes,E.indoor),(E.indoor,T.inXSDDate,Literal('2026-07-01',datatype=XSD.date)),(E.permanent,S.endTime,E.reportDate),(E.softwareUpdate,RDF.type,E.EquipmentReplacement),(E.outage,E.confirmedCause,E.causeHypothesis),(E.tess,E.continuousAcquisition,Literal(True)),(E.system,OWL.sameAs,E.tess)]
    for triple in cases:
        trial=g+Graph(); trial.add(triple)
        try: validate(trial)
        except AssertionError: continue
        raise AssertionError(f'Missed mutation {triple}')
    print(f'Negative controls: {len(cases)}/{len(cases)} PASS')
    import sys
    if '--explicit-only' in sys.argv: return
    from hashlib import sha256
    prior=run_path(str(ROOT/'test_kersaint_baseline.py'))
    files=sorted(prior['REF'].glob('*.ttl'))
    check(len(files)==12 and sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43','reference hash')
    core=ROOT.parents[2]/'ontology'/'oake.ttl'
    check(sha256(core.read_bytes()).hexdigest()=='9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd','core hash')
    g+=prior['load'](files+[core]); errors=prior['closure'](g)
    check(not errors,str(errors)); validate(g)
    print('OWL-RL PASS: OAKE + pinned SOSA/SSN 2023; PROV and TIME schemas not loaded')

if __name__=='__main__': main()
