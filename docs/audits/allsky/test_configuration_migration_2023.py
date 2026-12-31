"""Audit #167 - compare historical D and explicit SOSA/SSN 2023 migration."""
from rdflib import Graph, Namespace
from rdflib.compare import isomorphic
from test_configuration_reference_comparison import (
    ROOT, REF_ROOT, COMMON_REFS, REFS_2023, OAKE,
    closure, copy_graph, experimental, named, print_triples,
)


def main():
    old = Graph().parse(ROOT / 'configuration-model-d.ttl', format='turtle')
    new = Graph().parse(ROOT / 'configuration-model-d-2023.ttl', format='turtle')
    ssn = Namespace('http://www.w3.org/ns/ssn/')
    sosa = Namespace('http://www.w3.org/ns/sosa/')
    mapping = {ssn[t]: sosa[t] for t in ('System', 'Deployment', 'deployedSystem')}
    expected = Graph()
    for triple in old:
        expected.add(tuple(mapping.get(term, term) for term in triple))
    assert len(old) == len(new) == 129
    assert isomorphic(expected, new), 'Unexpected changes in migrated graph'
    print('Explicit migration integrity: PASS')
    for include_oake in (False, True):
        print(f'\n=== SOSA/SSN 2023; OAKE: {include_oake} ===')
        refs = Graph()
        for filename in COMMON_REFS:
            refs.parse(REF_ROOT / filename, format='turtle')
        for filename in REFS_2023:
            refs.parse(REF_ROOT / 'sosa-ssn-2023' / filename, format='turtle')
        if include_oake:
            refs.parse(OAKE, format='turtle')
        baseline = copy_graph(refs)
        baseline_errors = closure(baseline)
        print('Baseline diagnostics:', len(baseline_errors))
        sets = {}
        diagnostics = {}
        for label, model in [('D', old), ('D-2023', new)]:
            g = copy_graph(refs)
            for triple in model:
                g.add(triple)
            errors = closure(g)
            diagnostics[label] = errors - baseline_errors
            sets[label] = {t for t in g if named(t) and experimental(t)}
            print(label, 'total:', len(g), 'named local closure:', len(sets[label]),
                  'new diagnostics:', len(diagnostics[label]))
            for msg in sorted(diagnostics[label]):
                print(' ', msg)
        added = sets['D-2023'] - sets['D']
        lost = sets['D'] - sets['D-2023']
        print('Conserved:', len(sets['D'] & sets['D-2023']))
        print('Added:', len(added))
        print_triples(added)
        print('Lost:', len(lost))
        print_triples(lost)
        print('Named local closure equality:', 'PASS' if not added and not lost else 'DIFFERENT')
        print('No reasoner diagnostics:', 'PASS' if not baseline_errors and not any(diagnostics.values()) else 'REVIEW')


if __name__ == '__main__':
    main()
