"""Audit #167 - T12: OWL-RL reasoning with OAKE and reference ontologies."""
from pathlib import Path
from rdflib import Graph, URIRef, BNode, RDF, OWL
from owlrl import DeductiveClosure, OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
OAKE = REPO / "ontology" / "oake.ttl"
EX = 'https://example.org/oake/audit167/'
FILES = {
    'D': 'configuration-model-d.ttl',
    'D-OAKE': 'configuration-model-d-oake.ttl'
}
REFS = ('prov-o.ttl', 'saref.ttl', 'dcterms.ttl', 'sosa.ttl', 'ssn.ttl', 'owl-time.ttl')
# Capture diagnostic messages directly from the reasoner.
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

def main():
    refs = Graph()
    for filename in REFS:
        refs.parse(ROOT / 'reference-ontologies' / filename, format='turtle')
    print("Reference corpus:", len(refs), "triples")

    if not OAKE.is_file():
        raise FileNotFoundError(OAKE)

    oake = Graph()
    oake.parse(OAKE, format="turtle")

    print("OAKE ontology:", len(oake), "triples")

    for triple in oake:
        refs.add(triple)

    print("Combined corpus:", len(refs), "triples")
    from rdflib import Namespace

    OAKE_NS = Namespace('https://w3id.org/astrosemantics/oake/')
    TIME = Namespace('http://www.w3.org/2006/time#')
    TEST = Namespace(EX)

    probe = copy_graph(refs)
    probe.add((TEST.testResource, OAKE_NS.validDuring, TEST.testInterval))

    assert (TEST.testInterval, RDF.type, TIME.Interval) not in probe

    closure(probe)

    assert (TEST.testInterval, RDF.type, TIME.Interval) in probe
    print('T13.1c: PASS - time:Interval inferred')
    baseline = copy_graph(refs)
    baseline_errors = closure(baseline)
    base = set(baseline)
    print('Baseline:', len(refs), '->', len(base), 'triples')
    print('Baseline diagnostics:', len(baseline_errors))
    for msg in sorted(baseline_errors):
        print('  ', msg)
    results = {}
    for label, filename in FILES.items():
        g = copy_graph(refs)
        g.parse(ROOT / filename, format='turtle')
        before = set(g)
        errors = closure(g)
        delta = set(g) - before - base
        local = {t for t in delta if experimental(t)}
        stable = {t for t in local if named(t)}
        types = {t for t in stable if t[1] == RDF.type and t[2] != OWL.Thing}
        relations = {t for t in stable if t[1] not in (RDF.type, OWL.sameAs) }
        identities = {t for t in stable if t[1] == OWL.sameAs and t[0] != t[2]}
        results[label] = (len(g), len(delta), len(local), len(types), len(relations), len(identities), len(errors - baseline_errors))
        print('\n===', label, '===')
        print('Named types:')
        for t in sorted(types, key=str): print(' ', *t)
        print('Named relations:')
        for t in sorted(relations, key=str): print(' ', *t)
        print('Non-reflexive sameAs:')
        for t in sorted(identities, key=str): print(' ', *t)
        print('Local inferred triples with blank nodes:', len(local - stable))
        print('New diagnostic messages:')
        for msg in sorted(errors - baseline_errors): print(' ', msg)
    print('\nModel Total Delta Local Types Relations SameAs NewDiagnostics')
    for label, row in results.items(): print(label, *row)

if __name__ == '__main__':
    main()
