"""T10 exploratory OWL-RL checks; absence of entailment is not negation."""
from rdflib import Graph, OWL
from test_configuration_discriminating import ROOT, MODELS, EX, P, probe
from test_configuration_reasoning import REFS, closure, copy_graph


def merged(a,b):
    g=copy_graph(a)
    for t in b: g.add(t)
    return g


def main():
    refs=Graph()
    for name in REFS: refs.parse(ROOT/'reference-ontologies'/name, format='turtle')
    req=Graph().parse(ROOT/'configuration-discriminating-scenarios.ttl')
    failed=False
    for model,(filename,_,__) in MODELS.items():
        base=Graph().parse(ROOT/filename)
        baseline=merged(refs,base)
        errors0=closure(baseline)
        for letter in 'abcdef':
            case='t10'+letter
            explicit=probe(base,model,case,req,return_graph=True)
            g=merged(refs,explicit)
            errors=closure(g)-errors0
            delta=set(g)-set(baseline)
            identities=[t for t in delta if t[1]==OWL.sameAs and t[0]!=t[2] and any(str(x).startswith(str(EX)) for x in (t[0],t[2]))]
            candidates=set(req.objects(EX[case],EX.candidate))
            if letter=='d': candidates={EX.corrected}
            if letter=='f': candidates.add(EX.publishedRevision)
            forbidden=[]
            if letter in 'abef':
                for c in candidates:
                    for p in (P.specializationOf,P.alternateOf,EX.describesState):
                        forbidden.extend((c,p,o) for o in g.objects(c,p))
                    forbidden.extend((s,EX.usesConfiguration,c) for s in g.subjects(EX.usesConfiguration,c))
            if letter=='d':
                if set(g.objects(EX.corrected,EX.describesState)) != set(g.objects(EX.b1,EX.describesState)) or not set(g.objects(EX.corrected,EX.describesState)):
                    forbidden.append('Corrected description does not retain the same explicit state link')
                forbidden.extend((s,EX.usesConfiguration,EX.corrected) for s in g.subjects(EX.usesConfiguration,EX.corrected))
            if letter=='c':
                if not {EX.restoreEpisode1,EX.restoreEpisode2} <= set(g.subjects(EX.usesConfiguration,EX.b1)):
                    forbidden.append('Missing application episode')
            ok=not(errors or identities or forbidden)
            failed |= not ok
            print(model,case.upper(),'PASS' if ok else 'REVIEW',f'diagnostics={len(errors)} sameAs={len(identities)} flags={len(forbidden)}')
            for item in sorted([*errors,*identities,*forbidden],key=str): print('  ',item)
    print('Checks are bounded to selected entailments; normative review remains required.')
    return int(failed)

if __name__=='__main__': raise SystemExit(main())
