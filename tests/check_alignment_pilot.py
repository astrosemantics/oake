"""Usage: python tests/check_alignment_pilot.py PATH_TO_OAKE_ARCHIVE.zip
Requires RDFLib. Read-only checks on the supplied archive and candidate overlay.
"""
from pathlib import Path
from zipfile import ZipFile
import sys
from rdflib import Graph, Namespace, OWL

root = Path(__file__).resolve().parents[1]
g = Graph()
with ZipFile(sys.argv[1]) as archive:
    for name in ('allsky-kersaint-plabennec.ttl', 'tess-stars1523.ttl'):
        entry, = [p for p in archive.namelist() if p.endswith('/examples/' + name)]
        g.parse(data=archive.read(entry).decode('utf-8'), format='turtle')
base = len(g)
overlay = Graph().parse(root / 'examples/obsf-obsi-sosa-pilot.ttl', format='turtle')
assert not list(overlay.triples((None, OWL.sameAs, None)))
g += overlay
prefix = '''PREFIX sosa: <http://www.w3.org/ns/sosa/>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX ex: <https://w3id.org/astrosemantics/oake/examples/alignment/>
PREFIX tess: <https://w3id.org/astrosemantics/oake/examples/tess/>
PREFIX all: <https://w3id.org/astrosemantics/oake/examples/allsky/>
'''
checks = {
    'Professional system and catalogue cross-references': '''ASK { ex:green-bank-site sosa:hosts ?system . ?system a sosa:System ; rdfs:seeAlso ?a, ?b . FILTER(STRSTARTS(STR(?a), "https://www.ivoa.net/rdf/obsfacility#") && STRSTARTS(STR(?b), "https://www.ivoa.net/rdf/instrument#")) }''',
    'Two pilot deployments at the same observing place': '''ASK { ?d1 a sosa:Deployment ; sosa:deployedSystem all:allsky-kersaint-plabennec ; dcterms:spatial ?p . ?d2 a sosa:Deployment ; sosa:deployedSystem tess:stars1523 ; dcterms:spatial ?p . }''',
    'TESS-W photometric observation classified by UCD': '''ASK { ?obs sosa:madeBySensor tess:stars1523 ; dcterms:subject ?code . ?code skos:notation "phot.mag.sb" . }''',
    'TESS-W ambient air observation classified by WMO': '''ASK { ?obs sosa:madeBySensor tess:stars1523 ; sosa:observedProperty ?p . ?p dcterms:subject <http://codes.wmo.int/wmdr/ObservedVariableAtmosphere/12166> . }''',
    'Sky temperature is not classified as air temperature': '''ASK { FILTER NOT EXISTS { tess:sky-at-kergreach-temperature dcterms:subject <http://codes.wmo.int/wmdr/ObservedVariableAtmosphere/12166> } }''',
}
print(f'Base: {base} triples; overlay: {len(overlay)}; combined: {len(g)}')
for label, query in checks.items():
    assert bool(g.query(prefix + query)), label
    print('PASS:', label)
print(f'{len(checks)}/{len(checks)} SPARQL smoke checks passed')
