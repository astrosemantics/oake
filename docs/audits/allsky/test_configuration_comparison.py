"""Audit #167: compare explicit RDF query coverage, not normative semantics."""
from pathlib import Path
from rdflib import Graph, Namespace, Literal

EX = Namespace('https://example.org/oake/audit167/')
PREFIX = '''PREFIX ex: <https://example.org/oake/audit167/>
PREFIX ssn: <http://www.w3.org/ns/ssn/>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX saref: <https://saref.etsi.org/core/>
PREFIX time: <http://www.w3.org/2006/time#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX oake: <https://w3id.org/astrosemantics/oake/>
'''
MODELS = {
    'A': ('configuration-model-a.ttl', 'ex:describesSystem', 'saref:consistsOf'),
    'B': ('configuration-model-b.ttl', 'prov:specializationOf', 'dct:hasPart'),
    'C': ('configuration-modelling-pilot.ttl', 'ex:describesSystem', 'ex:recordsComponent'),
    'D': ('configuration-model-d.ttl', 'ex:describesState/prov:specializationOf', 'ex:recordsComponent'),
    'D-OAKE': ('configuration-model-d-oake.ttl', 'ex:describesState/prov:specializationOf', 'ex:recordsComponent'),
}

def evaluate(graph, link, component, validity='ex:validDuring'):
    def rows(query):
        query = query.replace('ex:validDuring', validity)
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
    # Half-open intervals [start, end); unknown end is not infinity.
    result['T05a'] = check(scenario('stationC', '''?config ex:validDuring ?i . ?i time:hasBeginning/time:inXSDDate ?start ; time:hasEnd/time:inXSDDate ?end . FILTER(?start <= "2026-02-01"^^xsd:date && "2026-02-01"^^xsd:date < ?end)'''), {(EX.photometer, EX.c1)})
    result['T05b'] = check('SELECT ?c ?start ?end WHERE { VALUES ?c { ex:b1 } ?c ex:validDuring ?i . ?i time:hasBeginning/time:inXSDDate ?start ; time:hasEnd/time:inXSDDate ?end . }', {(EX.b1, Literal('2026-01-01', datatype=Namespace('http://www.w3.org/2001/XMLSchema#').date), Literal('2026-03-01', datatype=Namespace('http://www.w3.org/2001/XMLSchema#').date))})
    result['T05c'] = check('SELECT ?c WHERE { ?c ex:validDuring ?i . FILTER NOT EXISTS { ?i time:hasEnd ?end } }', {(EX.a2,), (EX.b2,)})
    result['T05d'] = check('SELECT ?c ?month WHERE { ?c ex:validDuring/time:hasBeginning ?b . ?b time:inXSDgYearMonth ?month . FILTER NOT EXISTS { ?b time:inXSDDate ?day } }', {(EX.a1, Literal('2015-02', datatype=Namespace('http://www.w3.org/2001/XMLSchema#').gYearMonth))})
    result['T05e'] = check('SELECT ?old ?new WHERE { VALUES (?old ?new) { (ex:b1 ex:b2) } ?old ex:validDuring/time:hasEnd/time:inXSDDate ?end . ?new ex:validDuring/time:hasBeginning/time:inXSDDate ?start . FILTER(?end < ?start) }', {(EX.b1, EX.b2)})
    result['T05f'] = check('SELECT ?old ?new WHERE { VALUES (?old ?new) { (ex:c1 ex:c2) (ex:b1 ex:b2) } ?old ex:validDuring ?i . ?new ex:validDuring ?j . ?i time:hasBeginning/time:inXSDDate ?s1 ; time:hasEnd/time:inXSDDate ?e1 . ?j time:hasBeginning/time:inXSDDate ?s2 ; time:hasEnd/time:inXSDDate ?e2 . FILTER(?s1 < ?e2 && ?s2 < ?e1) }', {(EX.c1, EX.c2)})
    result['T06'] = check('SELECT ?new ?old ?source WHERE { ?new prov:wasRevisionOf ?old; prov:wasDerivedFrom ?source . ?old prov:wasDerivedFrom ?source . }', {(EX.a2, EX.a1, EX.fixture), (EX.b2, EX.b1, EX.fixture), (EX.c2, EX.c1, EX.fixture)})
    # Independent mutations of copies; never change the reference graph.
    def partial(remove, query, expected, setup=()):
        copy = Graph()
        for triple in graph:
            copy.add(triple)
        for triple in setup:
            copy.add(triple)
        for pattern in remove:
            if not any(copy.triples(pattern)):
                return 'FAIL'  # Ensure the mutation actually removes data.
            copy.remove(pattern)
        query = query.replace('ex:validDuring', validity)
        return 'PASS' if {tuple(row) for row in copy.query(PREFIX + query)} == expected else 'FAIL'
    TIME = Namespace('http://www.w3.org/2006/time#')
    predicates = {'saref:consistsOf': Namespace('https://saref.etsi.org/core/').consistsOf,
                  'dct:hasPart': Namespace('http://purl.org/dc/terms/').hasPart,
                  'ex:recordsComponent': EX.recordsComponent}
    result['T07a'] = partial([(EX.vb1, TIME.hasBeginning, None)],
        scenario('stationB', 'FILTER(?config = ex:b1) ?config ex:validDuring ?i . FILTER NOT EXISTS { ?i time:hasBeginning ?b }'), {(EX.cameraSystem, EX.b1)})
    result['T07b'] = partial([(EX.b1, predicates[component], EX.lensA)],
        scenario('stationB', f'FILTER(?config = ex:b1) FILTER NOT EXISTS {{ ?config {component} ?part }}'), {(EX.cameraSystem, EX.b1)})
    # Software and geography are absent from the reference fixtures: add
    # identical synthetic local assertions before testing their removal.
    result['T07c'] = partial([(EX.software, EX.softwareVersion, None)],
        'SELECT ?software WHERE { ex:b1 ex:usesSoftware ?software . FILTER NOT EXISTS { ?software ex:softwareVersion ?v } }', {(EX.software,)},
        [(EX.b1, EX.usesSoftware, EX.software), (EX.software, EX.softwareVersion, Literal('1.0'))])
    result['T07d'] = partial([(EX.c1, EX.sampleIntervalSeconds, None)],
        scenario('stationC', 'FILTER(?config = ex:c1) FILTER NOT EXISTS { ?config ex:sampleIntervalSeconds ?v }'), {(EX.photometer, EX.c1)})
    result['T07e'] = partial([(EX.vb1, TIME.hasEnd, None)],
        'SELECT ?old ?new WHERE { VALUES (?old ?new) { (ex:b1 ex:b2) } ?new <http://www.w3.org/ns/prov#wasRevisionOf> ?old . ?old ex:validDuring ?i . ?new ex:validDuring/time:hasBeginning ?b . FILTER NOT EXISTS { ?i time:hasEnd ?e } }', {(EX.b1, EX.b2)})
    GEO = Namespace('http://www.opengis.net/ont/geosparql#')
    result['T07f'] = partial([(EX.stationA, GEO.hasGeometry, None), (EX.geometry, GEO.asWKT, None)],
        'SELECT ?station ?place WHERE { ?station a ex:Station; ex:locatedIn ?place . FILTER NOT EXISTS { ?station <http://www.opengis.net/ont/geosparql#hasGeometry> ?g } }', {(EX.stationA, EX.syntheticTown)},
        [(EX.stationA, EX.locatedIn, EX.syntheticTown), (EX.stationA, GEO.hasGeometry, EX.geometry), (EX.geometry, GEO.asWKT, Literal('POINT(0 0)', datatype=GEO.wktLiteral))])
    result['T08'] = 'NOT TESTED'  # Requires entailment and semantic constraints.
    result['T09'] = 'NOT TESTED'  # Requires normative vocabulary review.
    return result

def main():
    results = {
        name: evaluate(
            Graph().parse(Path(__file__).with_name(file), format='turtle'),
            link,
            component,
            validity='oake:validDuring' if name == 'D-OAKE' else 'ex:validDuring'
        )
        for name, (file, link, component) in MODELS.items()
    }
    print(f'{"Test":<6}' + ''.join(f'{name:<15}' for name in MODELS))
    for test in results['A']:
        print(f'{test:<6}' + ''.join(f'{results[name][test]:<15}' for name in MODELS))
    return int(any(status == 'FAIL' for result in results.values() for status in result.values()))

if __name__ == '__main__':
    raise SystemExit(main())
