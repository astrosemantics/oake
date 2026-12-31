"""T10 structural probes. No normative verdict or closed-world claim.
Extensions are counted, not silently treated as native model features.
"""
from pathlib import Path
from rdflib import Graph, Namespace, Literal, RDF
from test_configuration_comparison import MODELS, EX
P = Namespace('http://www.w3.org/ns/prov#')
S = Namespace('http://www.w3.org/ns/ssn/')
D = Namespace('http://purl.org/dc/terms/')
T = Namespace('http://www.w3.org/2006/time#')
ROOT = Path(__file__).parent

def probe(base, model, case, requirements, return_graph=False):
    g = Graph()
    for t in base: g.add(t)
    extensions = set()
    def add(s,p,o,extension=False):
        g.add((s,p,o))
        if extension: extensions.add(o if p == RDF.type else p)
    def config(c):
        add(c,RDF.type,EX.Configuration); add(c,RDF.type,P.Entity)
    def candidate(c,s):
        config(c)
        # A/C describe a system, but do not distinguish intended applicability.
        # B/D need an independent link for candidates without realized states.
        if model in ('A','C'): add(c,EX.describesSystem,s)
        else: add(c,EX.intendedFor,s,True)
    def systems(c):
        return set(g.objects(c,EX.describesSystem)) | set(g.objects(c,EX.intendedFor))
    def unused(c):
        return not list(g.subjects(EX.usesConfiguration,c)) and not list(g.objects(c,EX.describesState)) and not list(g.objects(c,P.specializationOf))
    target = set(requirements.objects(EX[case],EX.expectedSystem))
    candidates = set(requirements.objects(EX[case],EX.candidate))
    if case in ('t10a','t10b','t10e'):
        for c in candidates:
            for s in target: candidate(c,s)
        ok = all(systems(c)==target and unused(c) for c in candidates)
    elif case=='t10c':
        # Two distinct application episodes; do not overwrite original validity.
        for episode,period in [(EX.restoreEpisode1,EX.vb1),(EX.restoreEpisode2,EX.vb2)]:
            add(episode,RDF.type,EX.ConfigurationApplication,True)
            add(episode,EX.usesConfiguration,EX.b1)
            add(episode,T.hasTime,period)
            add(episode,EX.appliedTo,EX.cameraSystem,True)
        ok = set(g.subjects(EX.usesConfiguration,EX.b1)) >= {EX.restoreEpisode1,EX.restoreEpisode2} and set(g.objects(EX.b1,EX.validDuring))==set(base.objects(EX.b1,EX.validDuring))
    elif case=='t10d':
        config(EX.corrected); add(EX.corrected,P.wasRevisionOf,EX.b1)
        if model=='D':
            for state in base.objects(EX.b1,EX.describesState): add(EX.corrected,EX.describesState,state)
            ok = bool(list(g.objects(EX.corrected,EX.describesState))) and set(g.objects(EX.corrected,EX.describesState))==set(base.objects(EX.b1,EX.describesState))
        else:
            # Explicit stable state is absent in A/B/C; introduce a local bridge.
            add(EX.correctionState,RDF.type,EX.SystemState,True)
            add(EX.correctionState,P.specializationOf,EX.cameraSystem)
            for c in (EX.b1,EX.corrected): add(c,EX.describesState,EX.correctionState,True)
            ok = set(g.objects(EX.b1,EX.describesState))==set(g.objects(EX.corrected,EX.describesState))
        ok = ok and unused_deployment(g,EX.corrected)
    else:
        config(EX.published)
        add(EX.published,D.identifier,Literal('synthetic-config-1'))
        add(EX.published,P.wasAttributedTo,EX.publisher)
        add(EX.publisher,RDF.type,P.Agent)
        add(EX.published,D.hasVersion,EX.publishedRevision)
        config(EX.publishedRevision); add(EX.publishedRevision,P.wasRevisionOf,EX.published)
        ok = unused(EX.published) and (EX.publishedRevision,P.wasRevisionOf,EX.published) in g and bool(list(g.objects(EX.published,D.identifier))) and bool(list(g.objects(EX.published,P.wasAttributedTo)))
    if return_graph: return g
    return ('PASS' if ok else 'FAIL',len(set(g)-set(base)),','.join(sorted(str(p).split('/')[-1] for p in extensions)) or '-')

def unused_deployment(g,c):
    return not list(g.subjects(EX.usesConfiguration,c))

def main():
    requirements=Graph().parse(ROOT/'configuration-discriminating-scenarios.ttl')
    failed=False
    print('Structural probes only; PASS is not semantic validation.')
    for model,(file,_,__) in MODELS.items():
        base=Graph().parse(ROOT/file)
        for letter in 'abcdef':
            case='t10'+letter
            status,count,ext=probe(base,model,case,requirements)
            print(f'{model} {case.upper()} {status:4} +{count:2} triples; extensions: {ext}')
            failed |= status=='FAIL'
    return int(failed)

if __name__=='__main__': raise SystemExit(main())
