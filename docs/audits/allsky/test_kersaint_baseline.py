"""OAKE #167 K01.2: documentary baseline, four OWL-RL profiles.
No writes to source graphs. Deprecated-module ablation is diagnostic only.
"""
from pathlib import Path
from hashlib import sha256
from rdflib import Graph, Namespace, RDF, OWL, URIRef
from owlrl import OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
REF = ROOT / 'reference-ontologies' / 'sosa-ssn-2023'
S = Namespace('http://www.w3.org/ns/sosa/')
SSN = Namespace('http://www.w3.org/ns/ssn/')
PREFIXES = ('https://w3id.org/astrosemantics/oake/examples/allsky/', 'https://w3id.org/astrosemantics/oake/examples/place/', 'urn:oake:pilot:stars1523:')

def check(ok, message):
    if not ok:
        raise AssertionError(message)

def load(paths):
    g = Graph()
    for path in paths:
        g.parse(path, format='turtle')
    return g

def closure(g):
    engine = OWLRL_Semantics(g, False, False, False)
    engine.closure()
    return list(engine.error_messages)

def local(x):
    return isinstance(x, URIRef) and str(x).startswith(PREFIXES)

def named(g):
    return {(s,p,o) for s,p,o in g if (local(s) or local(o)) and isinstance(s, URIRef) and isinstance(o, URIRef) and not (p == OWL.sameAs and s == o)}

def show(label, triples):
    print(f'  {label}: {len(triples)}')
    for s,p,o in sorted(triples, key=lambda t: tuple(map(str,t))):
        print('   ', s, p, o)

def main():
    files = sorted(REF.glob('*.ttl'))
    check(len(files)==12, 'Expected 12 modules')
    digest = sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()
    check(digest=='4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43', 'Reference digest mismatch')
    full = load(files)
    check(len(full)==1993, 'Unexpected reference size')
    check(not set(full.objects(None,OWL.imports))-set(full.subjects(RDF.type,OWL.Ontology)), 'Unresolved full corpus imports')
    core = REPO/'ontology'/'oake.ttl'
    check(sha256(core.read_bytes()).hexdigest()=='9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd', 'OAKE digest mismatch')
    source = REPO/'knowledge-graphs'/'allsky'/'kersaint-plabennec.ttl'
    raw = load([source])
    check((len(raw),len(set(raw.subjects())),len(set(raw.predicates())),len(set(raw.objects())))==(101,29,18,63), 'Baseline changed')
    print('Verified corpus and OAKE hashes; baseline SHA256:',sha256(source.read_bytes()).hexdigest())
    explicit = set(raw.triples((None,S.deployedSystem,None)))
    check(len(explicit)==3, 'Expected three explicit deployedSystem links')
    results = {}; failed = False
    for label, use_core, deprecated in [('P1',True,True),('P2',True,False),('P3',False,True),('P4',False,False)]:
        paths = [f for f in files if deprecated or not f.name.endswith('-deprecated.ttl')]
        if use_core: paths.append(core)
        base = load(paths)
        g = Graph(); g += base; g += raw
        before = len(g); base_before = len(base)
        base_errors = closure(base); errors = closure(g)
        inferred = named(g)-named(raw)-named(base)
        results[label] = inferred
        aliases = {t for t in named(g) if t[1]==OWL.sameAs}
        deployed = set(g.triples((None,S.deployedSystem,None)))
        deployed = {t for t in deployed if local(t[0]) or local(t[2])}
        print(f'\n{label}: OAKE={use_core}, deprecated={deprecated}')
        print(f'  Reference closure: {base_before} -> {len(base)}; combined: {before} -> {len(g)}; closure delta over reference: {len(g)-len(base)}')
        print('  New named local types:',sum(p==RDF.type for s,p,o in inferred))
        print('  New named local relations:',sum(p!=RDF.type for s,p,o in inferred))
        show('Explicit deployedSystem',explicit)
        show('Additional deployedSystem',deployed-explicit)
        show('Non-reflexive local sameAs',aliases)
        show('New named local statements',inferred)
        print('  Diagnostics reference/combined:',len(base_errors),len(errors))
        for error in base_errors+errors: print('   ',error)
        failed |= bool(base_errors or errors or aliases or not explicit <= deployed)
    for a,b in [('P1','P2'),('P3','P4'),('P1','P3'),('P2','P4')]:
        print(f'\nDifferential {a} versus {b}')
        show(f'Only {a}',results[a]-results[b]); show(f'Only {b}',results[b]-results[a])
    check(not failed,'Diagnostics, local aliases or missing explicit links require review')
    print('\nK01.2 PASS: integrity and bounded regression checks; inspect inference differences separately.')
    print('No OWL-DL consistency or factual completeness claim. Imports not fetched.')

if __name__=='__main__':
    main()
