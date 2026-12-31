"""Audit #167 - T13.1: validity property with SOSA/SSN 2023 and OAKE."""
from rdflib import Graph, Namespace, RDF, OWL
from rdflib.compare import isomorphic
from test_configuration_reference_comparison import (
    ROOT, REF_ROOT, COMMON_REFS, REFS_2023, OAKE, EX,
    closure, copy_graph, experimental, named, print_triples,
)


def main():
    ex = Namespace(EX)
    oake = Namespace('https://w3id.org/astrosemantics/oake/')
    time = Namespace('http://www.w3.org/2006/time#')
    old = Graph().parse(ROOT / 'configuration-model-d-2023.ttl', format='turtle')
    new = Graph().parse(ROOT / 'configuration-model-d-2023-oake.ttl', format='turtle')
    pairs = set(old.subject_objects(ex.validDuring))
    assert len(pairs) == 6 and len(old) == len(new) == 129
    expected = Graph()
    for s, p, o in old:
        expected.add((s, oake.validDuring if p == ex.validDuring else p, o))
    assert isomorphic(expected, new)
    print('Explicit migration integrity: PASS')
    refs = Graph()
    for filename in COMMON_REFS:
        refs.parse(REF_ROOT / filename, format='turtle')
    for filename in REFS_2023:
        refs.parse(REF_ROOT / 'sosa-ssn-2023' / filename, format='turtle')
    refs.parse(OAKE, format='turtle')
    baseline = copy_graph(refs)
    assert not closure(baseline), 'Baseline diagnostics'
    print('Baseline diagnostics: 0')
    probe = copy_graph(refs)
    probe.add((ex.validityProbe, oake.validDuring, ex.intervalProbe))
    assert (ex.intervalProbe, RDF.type, time.Interval) not in probe
    assert not closure(probe), 'Probe diagnostics'
    assert (ex.intervalProbe, RDF.type, time.Interval) in probe
    assert (ex.validityProbe, time.hasTime, ex.intervalProbe) in probe
    print('Range and superproperty probe: PASS')
    sets = {}
    for label, model in [('D-2023', old), ('D-2023-OAKE', new)]:
        g = copy_graph(refs)
        for t in model:
            g.add(t)
        errors = closure(g)
        assert not errors, errors
        # Ignore reflexive identity tautologies, but retain non-reflexive identities.
        sets[label] = {t for t in g if named(t) and experimental(t)
                       and not (t[1] == OWL.sameAs and t[0] == t[2])}
        identities = {t for t in sets[label] if t[1] == OWL.sameAs and t[0] != t[2]}
        assert not identities, identities
        count = sum((s, time.hasTime, o) in g for s, o in pairs)
        print(label, 'total:', len(g), 'named local closure (excluding reflexive sameAs):', len(sets[label]),
              'expected hasTime links:', count, '/ 6; diagnostics: 0; non-reflexive sameAs: 0')
        if label == 'D-2023-OAKE':
            assert count == 6
        else:
            assert count == 0, 'Unexpected hasTime links in control model'
    added = sets['D-2023-OAKE'] - sets['D-2023']
    lost = sets['D-2023'] - sets['D-2023-OAKE']
    print('Added named local triples:', len(added))
    print_triples(added)
    print('Lost named local triples:', len(lost))
    print_triples(lost)
    expected_lost = {(s, ex.validDuring, o) for s, o in pairs}
    expected_added = {(s, oake.validDuring, o) for s, o in pairs}
    expected_added |= {(s, time.hasTime, o) for s, o in pairs} - sets['D-2023']
    assert lost == expected_lost, 'Unexpected lost named local triples'
    assert added == expected_added, 'Unexpected added named local triples'
    print('Named local closure differential: PASS')
    print('T13.1 OWL-RL revalidation: PASS')


if __name__ == '__main__':
    main()
