"""T14.7e.6: offline historical and enriched regression; no publication approval."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime, timezone
from importlib.metadata import version
from run_chelmsford_regression import ROOT, REPO, TESTS

EXTRA = [('T14.7b','networks','T14.7b PASS'),('T14.7c','infrastructure_control','T14.7c PASS'),('T14.7d','services_quality','T14.7d PASS'),('T14.7e.2','dcat_dqv_profiles','T14.7e.2 PASS'),('T14.7e.3','enriched_assembly','T14.7e.3 PASS'),('T14.7e.4','enriched_shacl','T14.7e.4 PASS'),('T14.7e.5a','enriched_provenance','Documentary provenance PASS'),('T14.7e.5b','enriched_privacy','Bounded screening PASS')]

def final_graph(explicit_only=False):
    from rdflib import Graph, Namespace, Literal
    from rdflib.compare import isomorphic
    from test_chelmsford_dcat_dqv_profiles import PARTS, require, prepare
    from test_chelmsford_enriched_assembly import validate
    from test_chelmsford_provenance import EX, J
    data=Graph()
    for part in PARTS: data.parse(ROOT/f'chelmsford-skies-{part}.ttl')
    overlay=Graph().parse(ROOT/'chelmsford-skies-enriched-provenance.ttl')
    require(len(data)==706 and len(overlay)==96,'Component sizes')
    full=data+overlay
    require(len(full)==800,'Final union size')
    require(isomorphic(full,Graph().parse(data=full.serialize(format='turtle'),format='turtle')),'Round-trip')
    validate(full)
    for node in (EX.station,J.report):
        require(set(full.objects(node,EX.reviewStatus))=={Literal('pending-operator-review')},'Review status')
    print('Final explicit assembly: 800 triples; 2 shared triples; PASS')
    if explicit_only: return {'explicit':800}
    from owlrl import OWLRL_Semantics
    from pyshacl import validate as shacl
    from rdflib.namespace import SH
    profiles={n:Graph().parse(ROOT/f'{n}.ttl') for n in ('documentary-provenance-shapes','allsky-profile-shapes','chelmsford-skies-shapes','chelmsford-enriched-shapes')}
    existing=Graph().parse(REPO/'shapes/allsky-documentary.ttl')
    node=Namespace('https://w3id.org/astrosemantics/oake/examples/allsky/').NoPreciseLocationShape
    privacy=Graph()
    for t in existing.triples((node,None,None)):
        privacy.add(t)
        if t[1]==SH.property:
            for detail in existing.triples((t[2],None,None)): privacy.add(detail)
    require(len(privacy)>0,'Missing privacy shape')
    profiles['existing-privacy']=privacy
    checks=[]
    def check(g,phase):
        for name,shape in profiles.items():
            ok,_,message=shacl(g,shacl_graph=shape,inference='none',meta_shacl=True)
            require(ok,f'{phase}/{name}: {message}')
            checks.append(f'{phase}/{name}'); print(checks[-1]+': PASS')
    check(full,'explicit')
    base,extra,original=prepare()
    require(isomorphic(original,data),'Profile input mismatch')
    for name in ('dcat.ttl','skos.rdf','dqv.ttl'): base+=extra[name]
    require(len(base)==10621,'P2 reference size')
    combined=base+full; before=len(combined)
    engine=OWLRL_Semantics(combined,False,False,False); engine.closure()
    require(not engine.error_messages,str(engine.error_messages))
    validate(combined,explicit=False)
    check(combined,'P2')
    return dict(explicit=len(full),overlay=len(overlay),shared=2,reference=len(base),combined_explicit=before,combined_closure=len(combined),diagnostics=0,shacl_checks=checks)

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--json',type=Path); ap.add_argument('--explicit-only',action='store_true'); args=ap.parse_args()
    if args.explicit_only: final_graph(True); return 0
    if not __debug__: raise RuntimeError('Run without -O')
    start=time.perf_counter(); report={'started_utc':datetime.now(timezone.utc).isoformat(),'versions':{'python':sys.version.split()[0],**{n:version(n) for n in ('rdflib','owlrl','pyshacl')}},'tests':[]}
    ref=ROOT/'reference-ontologies'
    report['reference_sha256']={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted([REPO/'ontology/oake.ttl',*ref.glob('*.ttl'),* (ref/'sosa-ssn-2023').glob('*.ttl'),*(ref/'dcat-dqv').glob('*.ttl'),*(ref/'dcat-dqv').glob('*.rdf'),*ref.rglob('manifest.json')])}
    for step,suffix,marker in [(s,n,s+' PASS') for s,n in TESTS]+EXTRA:
        script=ROOT/f'test_chelmsford_{suffix}.py'; tick=time.perf_counter()
        print(f'\n=== {step}: {script.name} ===',flush=True)
        r=subprocess.run([sys.executable,str(script)],cwd=REPO,env=dict(os.environ,PYTHONOPTIMIZE='0',PYTHONIOENCODING='utf-8'),capture_output=True,text=True,encoding='utf-8',errors='replace')
        print(r.stdout); print(r.stderr,file=sys.stderr,end='')
        report['tests'].append(dict(id=step,script=script.name,status='PASS' if r.returncode==0 and marker in r.stdout else 'FAIL',returncode=r.returncode,seconds=round(time.perf_counter()-tick,3)))
    tick=time.perf_counter()
    try:
        report['final_graph']=final_graph(); status='PASS'
    except Exception as exc:
        print(f'Final graph FAIL: {exc}',file=sys.stderr); report['final_graph_error']=str(exc); status='FAIL'
    report['tests'].append(dict(id='final-graph',status=status,seconds=round(time.perf_counter()-tick,3)))
    report['passed']=sum(t['status']=='PASS' for t in report['tests']); report['total']=len(report['tests']); report['status']='PASS' if report['passed']==report['total'] else 'FAIL'; report['seconds']=round(time.perf_counter()-start,3)
    if args.json: args.json.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"T14.7e.6 {report['status']}: {report['passed']}/{report['total']} tests; {report['seconds']}s; publication review pending")
    return int(report['status']!='PASS')

if __name__=='__main__': sys.exit(main())
