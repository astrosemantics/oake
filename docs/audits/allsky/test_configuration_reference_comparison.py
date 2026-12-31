"""Audit #167 - T13.0: differential OWL-RL reference corpus comparison."""
from pathlib import Path
from rdflib import Graph, URIRef, BNode, RDF, OWL
from owlrl import OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
OAKE = REPO / 'ontology' / 'oake.ttl'
EX = 'https://example.org/oake/audit167/'
FILES = {'A': 'configuration-model-a.ttl', 'B': 'configuration-model-b.ttl', 'C': 'configuration-modelling-pilot.ttl', 'D': 'configuration-model-d.ttl'}
REF_ROOT = ROOT / 'reference-ontologies'
COMMON_REFS = ('prov-o.ttl', 'saref.ttl', 'dcterms.ttl', 'owl-time.ttl')
REFS_2017 = ('sosa.ttl', 'ssn.ttl')
REFS_2023 = ('sosa-actuation.ttl', 'sosa-common.ttl', 'sosa-deprecated.ttl', 'sosa-observation.ttl', 'sosa-sampling.ttl', 'sosa.ttl', 'ssn-actuation.ttl', 'ssn-common.ttl', 'ssn-deprecated.ttl', 'ssn-observation.ttl', 'ssn-sampling.ttl', 'ssn.ttl')
ENVIRONMENTS = (('E1', '2017', True), ('E2', '2023', True), ('E3', '2023', False))


def closure(g):
    engine = OWLRL_Semantics(g, False, False, False)
    engine.closure()
    return set(engine.error_messages)


def copy_graph(source):
    g = Graph()
    for t in source:
        g.add(t)
    return g


def experimental(t):
    return any(isinstance(v, URIRef) and str(v).startswith(EX) for v in (t[0], t[2]))


def named(t):
    return not any(isinstance(v, BNode) for v in t)


def print_triples(triples):
    for t in sorted(triples, key=str):
        print(' ', *t)


def evaluate_environment(env, edition, include_oake):
    print(f'\n{"=" * 60}')
    print(f'{env}: SOSA/SSN {edition} - OAKE: {include_oake}')
    print('=' * 60)
    refs = Graph()
    for filename in COMMON_REFS:
        refs.parse(REF_ROOT / filename, format='turtle')
    if edition == '2017':
        for filename in REFS_2017:
            refs.parse(REF_ROOT / filename, format='turtle')
    elif edition == '2023':
        for filename in REFS_2023:
            refs.parse(REF_ROOT / 'sosa-ssn-2023' / filename, format='turtle')
    else:
        raise ValueError(f'Unknown edition: {edition}')
    print('Reference corpus:', len(refs), 'triples')
    if include_oake:
        oake = Graph().parse(OAKE, format='turtle')
        print('OAKE ontology:', len(oake), 'triples')
        for triple in oake:
            refs.add(triple)
    print('Combined corpus:', len(refs), 'triples')
    baseline = copy_graph(refs)
    baseline_errors = closure(baseline)
    base = set(baseline)
    print('Baseline:', len(refs), '->', len(base), 'triples')
    print('Baseline diagnostics:', len(baseline_errors))
    for msg in sorted(baseline_errors):
        print(' ', msg)
    results = {}
    inferred_sets = {}
    for label, filename in FILES.items():
        g = copy_graph(refs)
        g.parse(ROOT / filename, format='turtle')
        before = set(g)
        errors = closure(g)
        delta = set(g) - before - base
        local = {t for t in delta if experimental(t)}
        stable = {t for t in local if named(t)}
        types = {t for t in stable if t[1] == RDF.type and t[2] != OWL.Thing}
        relations = {t for t in stable if t[1] not in (RDF.type, OWL.sameAs)}
        identities = {t for t in stable if t[1] == OWL.sameAs and t[0] != t[2]}
        inferred_sets[label] = {'types': types, 'relations': relations, 'identities': identities}
        results[label] = (len(g), len(delta), len(local), len(types), len(relations), len(identities), len(errors - baseline_errors))
        print('\n===', label, '===')
        print('Named types:')
        print_triples(types)
        print('Named relations:')
        print_triples(relations)
        print('Non-reflexive sameAs:')
        print_triples(identities)
        print('Local inferred triples with blank nodes:', len(local - stable))
        print('New diagnostic messages:')
        for msg in sorted(errors - baseline_errors):
            print(' ', msg)
    print('\nModel Total Delta Local Types Relations SameAs NewDiagnostics')
    for label, row in results.items():
        print(label, *row)
    return inferred_sets


def compare_environments(all_sets, source, target):
    print(f'\n=== Differential comparison: {source} -> {target} ===')
    rows = []
    for label in FILES:
        for category in ('types', 'relations', 'identities'):
            old = all_sets[source][label][category]
            new = all_sets[target][label][category]
            added, removed = new - old, old - new
            rows.append((label, category, len(old & new), len(added), len(removed)))
            print(f'\n{label} / {category}: +{len(added)} -{len(removed)}')
            print('Added:')
            print_triples(added)
            print('Removed:')
            print_triples(removed)
    print('\nModel Category Retained Added Removed')
    for row in rows:
        print(*row)


def main():
    all_sets = {}
    for env, edition, include_oake in ENVIRONMENTS:
        all_sets[env] = evaluate_environment(env, edition, include_oake)
    compare_environments(all_sets, 'E1', 'E2')
    compare_environments(all_sets, 'E3', 'E2')
    print('\nScope: named local inferred triples only; excludes blank nodes, owl:Thing types and reflexive owl:sameAs.')


if __name__ == '__main__':
    main()
