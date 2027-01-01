"""T14.7e.5: bounded screening of Chelmsford documentary files only."""
import csv
from rdflib import Graph
import test_chelmsford_privacy as old
from test_chelmsford_enriched_provenance import ROOT, PARTS

def main():
    old.HOSTS.update({'allsky-map.com','www.thomasjacquin.com','w3id.org','www.dublincore.org','www.openarchives.org'})
    old.main()
    g=Graph()
    for part in old.PARTS + PARTS + ('enriched-provenance',):
        path=ROOT/f'chelmsford-skies-{part}.ttl'
        assert not old.scan(path.read_text(encoding='utf-8-sig')), f'Review {path.name}'
        g.parse(path)
    assert not old.graph_findings(g), 'RDF screening requires review'
    for name in ('chelmsford-skies-case-study.md','semantic-gap-analysis.md','chelmsford-skies-operator-review.md'):
        assert not old.scan((ROOT/name).read_text(encoding='utf-8-sig')), f'Review {name}'
    for value in ('https://allsky-map.com/?token=sample','https://private.example.net/','https://user:pass@chelmsfordskies.co.uk/'):
        assert old.scan(value), 'Negative control missed'
    print(f'Enriched RDF: {len(g)} triples; additional documents: 3; extra negative controls: 3/3 PASS')
    print('Bounded screening PASS; no media, Git history or external URL inspection; manual review required')
if __name__=='__main__': main()
