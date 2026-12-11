from pathlib import Path
from rdflib import Graph, OWL
p = Path(__file__).resolve().parents[1] / 'examples/wmo-phenomenon-pilot.ttl'
g = Graph().parse(p, format='turtle')
assert not list(g.triples((None, OWL.sameAs, None)))
prefix = '''PREFIX sosa: <http://www.w3.org/ns/sosa/>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX ex: <https://example.org/oake-demo/>
'''
queries = [
'''ASK { ?o a sosa:Observation ; sosa:hasFeatureOfInterest ?f ; sosa:observedProperty ?p ; sosa:hasResult ?r . ?r dcterms:subject <http://codes.wmo.int/bufr4/codeflag/0-20-063/82> . FILTER(?f != ?p && ?p != ?r && ?f != ?r) }''',
'''ASK { FILTER NOT EXISTS { ?o sosa:observedProperty <http://codes.wmo.int/bufr4/codeflag/0-20-063/82> } }'''
]
for q in queries:
    assert bool(g.query(prefix + q)), q
print(f'{len(g)} triples; {len(queries)}/{len(queries)} synthetic WMO smoke checks passed')
