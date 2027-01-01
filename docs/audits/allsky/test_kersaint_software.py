"""K04.3 bounded software checks; run with pinned local reference corpus."""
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
    def exact(s,p,*objects): check(set(g.objects(s,p))==set(objects), str(p))
    exact(E.system,E.usesSoftware,E.allskyInstall)
    exact(E.allskyInstall,E.instanceOf,E.allsky)
    exact(E.allskyInstall,E.runsOn,E.computer)
    exact(E.allskyInstall,E.reportedRelease,E.allskyRelease)
    exact(E.allskyRelease,E.releaseOf,E.allsky)
    exact(E.allskyRelease,SC.softwareVersion,Literal('v2026.10.01'))
    exact(E.softwareUpdate,E.reportedRelease,E.allskyRelease)
    exact(E.computer,E.actualOS,E.raspberryPiOS)
    exact(E.computer,E.reportedConnectivity,E.wifi)
    exact(E.system,E.reportedMonitoringIntegration,E.homeAssistantSystem)
    exact(E.allskyInstall,E.reportedConfiguration,E.acquisitionSettings)
    exact(E.acquisitionSettings,E.nightIntervalSeconds,Literal(12))
    exact(E.acquisitionSettings,E.dayIntervalSeconds,Literal(90))
    exact(E.allskyInstall,E.reportedNativeIndicators,E.starCount,E.issVisibility,E.lunarPhase)
    check(set(g.subjects(SC.softwareVersion,None))=={E.allskyRelease} or {s for s in g.subjects(SC.softwareVersion,None) if str(s).startswith(str(E))}=={E.allskyRelease},'unknown versions')
    check(not list(g.objects(E.homeAssistantSystem,E.runsOn)), 'unknown HA host')
    check(not any(list(g.triples((None,p,None))) for p in (E.measuredIntervalSeconds,E.moduleIdentifier,E.currentlyRunning)), 'unsupported runtime claims')
    check(not any(s!=o and (str(s).startswith(str(E)) or str(o).startswith(str(E))) for s,o in g.subject_objects(OWL.sameAs)), 'identity merge')
def main():
    g=Graph().parse(ROOT/'kersaint-plabennec-software.ttl',format='turtle')
    with (ROOT/'kersaint-plabennec-inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows={r['id']:r for r in csv.DictReader(f)}
    ids={str(o) for o in g.objects(None,E.evidence)}
    check(ids <= rows.keys() and all(rows[i]['evidence_status'] in ('operator-confirmed','baseline-reported') for i in ids),'evidence links')
    validate(g); print(f'Explicit graph PASS: {len(g)} triples; {len(ids)} evidence IDs')
    cases=[(E.system,E.usesSoftware,E.homeAssistantSystem),(E.allskyInstall,E.instanceOf,E.allskyRelease),(E.allskyInstall,E.runsOn,E.tess),(E.allskyRelease,SC.softwareVersion,Literal('unknown')),(E.raspberryPiOS,SC.softwareVersion,Literal('13')),(E.acquisitionSettings,E.nightIntervalSeconds,Literal(90)),(E.acquisitionSettings,E.dayIntervalSeconds,Literal(12)),(E.acquisitionSettings,E.measuredIntervalSeconds,Literal(12)),(E.homeAssistantSystem,E.runsOn,E.computer),(E.allskyInstall,E.moduleIdentifier,Literal('unknown')),(E.allskyInstall,E.currentlyRunning,Literal(True)),(E.allskyInstall,OWL.sameAs,E.allsky)]
    for triple in cases:
        trial=g+Graph(); trial.add(triple)
        try: validate(trial)
        except AssertionError: continue
        raise AssertionError(f'Missed mutation {triple}')
    print(f'Negative controls: {len(cases)}/{len(cases)} PASS')
    history=run_path(str(ROOT/'test_kersaint_history.py')); identity=run_path(str(ROOT/'test_kersaint_identity.py'))
    combined=g+Graph().parse(ROOT/'kersaint-plabennec-history.ttl',format='turtle')+Graph().parse(ROOT/'kersaint-plabennec-identity.ttl',format='turtle')
    hardware=run_path(str(ROOT/'test_kersaint_hardware.py'))
    combined+=Graph().parse(ROOT/'kersaint-plabennec-hardware.ttl',format='turtle')
    hardware['validate'](combined)
    validate(combined); history['validate'](combined); identity['validate'](combined)
    print(f'K03 + K04.1 + K04.2 integration PASS: {len(combined)} distinct triples')
    if '--explicit-only' in sys.argv: return
    prior=run_path(str(ROOT/'test_kersaint_baseline.py')); files=sorted(prior['REF'].glob('*.ttl'))
    check(len(files)==12 and sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43','reference hash')
    core=ROOT.parents[2]/'ontology'/'oake.ttl'
    check(sha256(core.read_bytes()).hexdigest()=='9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd','core hash')
    combined+=prior['load'](files+[core]); errors=prior['closure'](combined)
    check(not errors,str(errors)); hardware['validate'](combined); validate(combined); history['validate'](combined); identity['validate'](combined)
    print('OWL-RL PASS: OAKE + pinned SOSA/SSN 2023; external PROV, TIME, Schema.org and DCTERMS schemas not loaded')
if __name__=='__main__': main()
