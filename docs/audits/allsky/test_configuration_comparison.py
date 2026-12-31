"""Audit #167: compare explicit RDF query coverage, not normative semantics."""
from pathlib import Path
from rdflib import Graph, Namespace, Literal

EX = Namespace('https://example.org/oake/audit167/')
PREFIX = '''PREFIX ex: <https://example.org/oake/audit167/>
PREFIX ssn: <http://www.w3.org/ns/ssn/>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX saref: <https://saref.etsi.org/core/>
PREFIX dct: <http://purl.org/dc/terms/>
'''
MODELS = {
    'A': ('configuration-model-a.ttl', 'ex:describesSystem', 'saref:consistsOf'),
    'B': ('configuration-model-b.ttl', 'prov:specializationOf', 'dct:hasPart'),
    'C': ('configuration-modelling-pilot.ttl', 'ex:describesSystem', 'ex:recordsComponent'),
}

def evaluate(graph, link, component):
    def rows(query):
        return {tuple(row) for row in graph.query(PREFIX + query)}
    def check(query, expected):
        return 'PASS' if rows(query) == expected else 'FAIL'
    def scenario(station, extra='', variables=''):
        return f'''SELECT ?system ?config {variables} WHERE {{
          ?d ex:atStation ex:{station}; ssn:deployedSystem ?system;
             ex:usesConfiguration ?config .
          ?config {link} ?system . {extra}
        }}'''
    result = {}
    result['T01'] = check(scenario('stationA'), {(EX.mk1, EX.a1), (EX.mk2, EX.a2)})
    result['T02'] = check(scenario('stationB', f'?config {component} ?lens .', '?lens'), {(EX.cameraSystem, EX.b1, EX.lensA), (EX.cameraSystem, EX.b2, EX.lensB)})
    result['T03'] = check(scenario('stationC', '?config ex:sampleIntervalSeconds ?seconds .', '?seconds'), {(EX.photometer, EX.c1, Literal(60)), (EX.photometer, EX.c2, Literal(30))})
    # Explicit graph separation only; no OWL entailment or inequality claim.
    result['T04'] = check(f'SELECT ?c ?s WHERE {{ ?c a ex:Configuration; {link} ?s . ?s a ssn:System . FILTER(?c != ?s) }}', {(EX.a1, EX.mk1), (EX.a2, EX.mk2), (EX.b1, EX.cameraSystem), (EX.b2, EX.cameraSystem), (EX.c1, EX.photometer), (EX.c2, EX.photometer)})
    result['T05'] = 'NOT COVERED'  # Fixtures have no validity dates.
    result['T06'] = check('SELECT ?new ?old ?source WHERE { ?new prov:wasRevisionOf ?old; prov:wasDerivedFrom ?source . ?old prov:wasDerivedFrom ?source . }', {(EX.a2, EX.a1, EX.fixture), (EX.b2, EX.b1, EX.fixture), (EX.c2, EX.c1, EX.fixture)})
    result['T07'] = 'NOT TESTED'  # Requires explicit incomplete-data scenarios.
    result['T08'] = 'NOT TESTED'  # Requires entailment and semantic constraints.
    result['T09'] = 'NOT TESTED'  # Requires normative vocabulary review.
    return result

def main():
    results = {name: evaluate(Graph().parse(Path(__file__).with_name(file), format='turtle'), link, component) for name, (file, link, component) in MODELS.items()}
    print(f'{"Test":<6}' + ''.join(f'{name:<15}' for name in MODELS))
    for test in results['A']:
        print(f'{test:<6}' + ''.join(f'{results[name][test]:<15}' for name in MODELS))
    return int(any(status == 'FAIL' for result in results.values() for status in result.values()))

if __name__ == '__main__':
    raise SystemExit(main())
