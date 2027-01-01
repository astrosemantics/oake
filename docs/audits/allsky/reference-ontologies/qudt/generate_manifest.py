"""Verify the pinned distribution; never silently replace the manifest."""
import argparse
import hashlib
import json
from pathlib import Path
from rdflib import Graph, RDF, OWL, URIRef

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))


def verify(path):
    data = Path(path).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if len(data) != MANIFEST['bytes'] or digest != MANIFEST['sha256']:
        raise ValueError('Pinned byte size or SHA-256 mismatch')
    graph = Graph().parse(data=data, format='turtle')
    ontology = URIRef(MANIFEST['ontology'])
    if (len(graph) != MANIFEST['triples']
            or set(graph.subjects(RDF.type, OWL.Ontology)) != {ontology}
            or (ontology, OWL.versionIRI, ontology) not in graph
            or sorted(map(str, graph.objects(ontology, OWL.imports))) != sorted(MANIFEST['imports'])):
        raise ValueError('Pinned RDF metadata mismatch')
    print(f'PASS: {len(graph)} triples; SHA-256 {digest}')
    print('Direct imports:', ', '.join(MANIFEST['imports']))
    print('Import closure and semantic consistency not tested.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', type=Path, default=ROOT / MANIFEST['file'])
    verify(parser.parse_args().file)
