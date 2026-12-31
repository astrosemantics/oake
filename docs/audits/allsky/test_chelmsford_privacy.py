"""T14.6c: bounded publication-profile screening, not anonymisation."""
import csv
import ipaddress
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from rdflib import Graph, URIRef

ROOT = Path(__file__).resolve().parent
PARTS = ('identity', 'history', 'environment', 'software', 'nightly', 'provenance')
FIELDS = {'lat', 'long', 'lon', 'latitude', 'longitude', 'aswkt', 'asgml', 'asgeojson', 'hasgeometry', 'streetaddress', 'postalcode', 'postcode', 'homeaddress', 'exactcoordinates', 'password', 'apikey', 'accesstoken', 'privatekey', 'macaddress', 'ipaddress'}
HOSTS = {'example.org', 'www.w3.org', 'purl.org', 'github.com', 'chelmsfordskies.co.uk', 'saref.etsi.org', 'schema.org', 'astrobin.com', 'www.astrobin.com'}
PATTERNS = {
    'coordinate pair': r'(?<![\w.])[-+]?\d{1,2}\.\d{3,}\s*[,; ]\s*[-+]?\d{1,3}\.\d{3,}(?![\w.])',
    'UK postcode': r'\b[A-Z]{1,2}\d[A-Z\d]?\s+\d[A-Z]{2}\b',
    'email': r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b',
    'credential assignment': r'\b(?:password|api[_-]?key|access[_-]?token|secret)\s*[:=]\s*[\w-]{4,}',
    'MAC address': r'\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b',
    'street address candidate': r'\b\d{1,5}\s+(?:[A-Za-z]+\s+){1,4}(?:Street|Road|Lane|Avenue|Drive|Close|Way)\b',
}

def scan(value):
    value = unquote(str(value))
    findings = {name for name, pattern in PATTERNS.items() if re.search(pattern, value, re.I)}
    for match in re.findall(r'(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])', value):
        try:
            ipaddress.ip_address(match)
            findings.add('IPv4 candidate')
        except ValueError:
            pass
    for url in re.findall(r'https?://[^\s<>"\]\)]+', value):
        parsed = urlsplit(url.rstrip('.,;'))
        if parsed.hostname not in HOSTS or parsed.username or parsed.password or parsed.query:
            findings.add('URL requires review')
    return findings

def field(value):
    return re.sub(r'[^a-z0-9]', '', re.split(r'[/#]', str(value))[-1].lower())

def graph_findings(graph):
    result = set()
    for s, p, o in graph:
        if field(p) in FIELDS:
            result.add('restricted predicate')
        for term in (s, p, o):
            result.update(scan(term))
    return result

def main():
    g = Graph()
    for part in PARTS:
        path = ROOT / f'chelmsford-skies-{part}.ttl'
        g.parse(path)
        assert not scan(path.read_text(encoding='utf-8-sig')), f'Text review needed: {path.name}'
    assert not graph_findings(g), 'RDF privacy screening requires review'
    with (ROOT / 'chelmsford-skies-inventory.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert [r['value'] for r in rows if r['property'] == 'public locality'] == ['Chelmsford, Essex, UK']
    for row in rows:
        assert field(row['property']) not in FIELDS, f"Restricted field: {row['id']}"
        assert not any(scan(v) for v in row.values()), f"Review inventory row {row['id']}"
    assert not scan((ROOT / 'chelmsford-skies-coverage.md').read_text(encoding='utf-8-sig')), 'Coverage document requires review'
    cases = ['51.12345, 0.12345', 'ZZ1 1ZZ', 'test@example.org', 'password=example123', '192.0.2.1', '00:11:22:33:44:55', '12 Example Road', 'https://example.org/?token=sample']
    for case in cases:
        assert scan(case), 'Negative control missed'
    probe = Graph().parse(data='<urn:test:s> <http://www.w3.org/2003/01/geo/wgs84_pos#lat> 1 .', format='turtle')
    assert 'restricted predicate' in graph_findings(probe)
    print(f'RDF: {len(g)} triples; inventory: {len(rows)} rows; coverage document: PASS')
    print('Negative controls: 9/9')
    print('T14.6c PASS. Bounded screening only; manual review and operator approval required.')

if __name__ == '__main__':
    main()
