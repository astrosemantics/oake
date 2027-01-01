"""OAKE #167 K01.3: individual and combined vocabulary extensions.
Offline OWL-RL; no source writes. Requires committed K01.2 helper.
"""
from test_kersaint_baseline import (
    ROOT, REPO, REF, S, RDF, OWL, Graph, sha256,
    check, load, closure, local, named, show,
)

PINS = {
    'prov-o.ttl': ('7d203989f67b38bca572253942acc5a1bf24ce3ccfece16f072dcb4be2b79a96', 1146),
    'saref.ttl': ('d3d859e57c7a07558a8c674868eb37a5f529636876ac7f4b26c140b2bedb218a', 1746),
    'dcterms.ttl': ('13df401072dd7015bf9d75162f3e41c8138075304b7b9cc1aa1e9c16db976797', 700),
    'owl-time.ttl': ('251bd6970b0d7a5efa97ff681afe81a297df85deab3d860fa4f8eeba72d8f16c', 1296),
}


def main():
    files = sorted(REF.glob('*.ttl'))
    check(len(files) == 12, 'Expected 12 SOSA/SSN modules')
    digest = sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()
    check(digest == '4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43', 'SOSA/SSN digest mismatch')
    full = load(files)
    check(len(full) == 1993, 'Unexpected SOSA/SSN size')
    check(not set(full.objects(None, OWL.imports)) - set(full.subjects(RDF.type, OWL.Ontology)), 'Unresolved SOSA/SSN imports')
    core = REPO / 'ontology' / 'oake.ttl'
    check(sha256(core.read_bytes()).hexdigest() == '9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd', 'OAKE digest mismatch')
    source = REPO / 'knowledge-graphs' / 'allsky' / 'kersaint-plabennec.ttl'
    check(sha256(source.read_bytes()).hexdigest() == '634b26ea024806145b4b5d4c282d35b57d8619ed2c032d51bc9890034217b714', 'Baseline digest mismatch')
    raw = load([source])
    check(len(raw) == 101, 'Baseline size changed')
    explicit = set(raw.triples((None, S.deployedSystem, None)))
    check(len(explicit) == 3, 'Expected three deployment links')
    for filename, (digest, count) in PINS.items():
        path = REF.parent / filename
        check(sha256(path.read_bytes()).hexdigest() == digest, f'{filename}: digest mismatch')
        check(len(load([path])) == count, f'{filename}: size mismatch')
        print(f'Verified {filename}: {count} triples')
    profiles = {'P1': (), **{f'P{i}': (name,) for i, name in enumerate(PINS, 5)}, 'P9': tuple(PINS)}
    results = {}
    failed = False
    for label, extensions in profiles.items():
        base = load(files + [core] + [REF.parent / n for n in extensions])
        g = Graph(); g += base; g += raw
        before, base_before = len(g), len(base)
        unresolved = set(base.objects(None, OWL.imports)) - set(base.subjects(RDF.type, OWL.Ontology))
        base_errors, errors = closure(base), closure(g)
        inferred = named(g) - named(raw) - named(base)
        results[label] = inferred
        aliases = {t for t in named(g) if t[1] == OWL.sameAs}
        deployed = {t for t in g.triples((None, S.deployedSystem, None)) if local(t[0]) or local(t[2])}
        print(f'\n{label}: {", ".join(extensions) or "K01.2 reference"}')
        print(f'  Reference: {base_before} -> {len(base)}; combined: {before} -> {len(g)}; delta: {len(g)-len(base)}')
        print('  New named local types:', sum(p == RDF.type for s,p,o in inferred))
        print('  New named local relations:', sum(p != RDF.type for s,p,o in inferred))
        print('  Unresolved imports (not fetched):', sorted(map(str, unresolved)))
        show('Additional deployedSystem', deployed - explicit)
        show('Non-reflexive local sameAs', aliases)
        print('  Diagnostics reference/combined:', len(base_errors), len(errors))
        for error in base_errors + errors: print('   ', error)
        failed |= bool(base_errors or errors or aliases or not explicit <= deployed or not set(raw) <= set(g))
        if label == 'P1':
            check((len(base), len(g), len(inferred)) == (7470, 7778, 43), 'K01.2 P1 regression mismatch')
            check(deployed == explicit, 'P1 deployment regression mismatch')
        else:
            show('Only in extended profile versus P1', inferred - results['P1'])
            show('Only in P1', results['P1'] - inferred)
    union = set.union(*(results[p] for p in ('P5','P6','P7','P8')))
    print('\nCombined versus union of individual named local inference sets')
    show('Only P9 (candidate cross-vocabulary effects)', results['P9'] - union)
    show('Only individual profiles (review reference subtraction)', union - results['P9'])
    check(not failed, 'Diagnostics, local aliases or lost explicit statements require review')
    print('\nK01.3 PASS: bounded integrity and regression checks; inspect inference differences separately.')
    print('No OWL-DL consistency or factual completeness claim. Imports not fetched.')


if __name__ == '__main__':
    main()
