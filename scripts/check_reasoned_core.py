"""Check named OAKE classes in a ROBOT/HermiT reasoned RDF graph."""
import argparse
from rdflib import Graph, OWL, RDF, RDFS, URIRef

NS = 'https://w3id.org/astrosemantics/oake/'


def check(core, reasoned):
    classes = {c for c in core.subjects(RDF.type, OWL.Class)
               if isinstance(c, URIRef) and str(c).startswith(NS)}
    if not classes:
        raise ValueError('No named OAKE classes in logical projection')
    missing = classes - set(reasoned.subjects(RDF.type, OWL.Class))
    unsat = {c for c in classes if (c, OWL.equivalentClass, OWL.Nothing) in reasoned
             or (OWL.Nothing, OWL.equivalentClass, c) in reasoned
             or (c, RDFS.subClassOf, OWL.Nothing) in reasoned}
    if missing or unsat:
        raise ValueError(f'Missing classes: {sorted(map(str, missing))}; unsatisfiable classes: {sorted(map(str, unsat))}')
    return len(classes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('core')
    parser.add_argument('reasoned')
    args = parser.parse_args()
    count = check(Graph().parse(args.core, format='turtle'), Graph().parse(args.reasoned, format='xml'))
    print(f'{count} named OAKE classes retained; no explicit bottom-class entailment found')
