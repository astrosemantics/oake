import json
import hashlib
from pathlib import Path
from rdflib import Graph, OWL, RDF, DCTERMS

root = Path(__file__).resolve().parent

sources = {
    "prov-o.ttl": "https://www.w3.org/ns/prov-o.ttl",
    "saref.ttl": "https://saref.etsi.org/core/v3.2.1/saref.ttl",
    "dcterms.ttl": "https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_terms.ttl",
    "sosa.ttl": "https://www.w3.org/ns/sosa/sosa.ttl",
    "ssn.ttl": "https://www.w3.org/ns/ssn/ssn.ttl",
    "owl-time.ttl": "https://www.w3.org/2006/time#2016"
}

def values(graph, predicate):
    return sorted(set(str(v) for v in graph.objects(None, predicate)))

manifest = {
    "manifest_version": 1,
    "purpose": "OAKE issue #167 semantic modelling audit",
    "ontologies": []
}

for filename, url in sorted(sources.items()):
    path = root / filename
    graph = Graph()
    graph.parse(path, format="turtle")

    entry = {
        "filename": filename,
        "source_url": url,
        "accept": "text/turtle",
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "triple_count": len(graph),
        "ontology_iris": sorted(
            str(s) for s in graph.subjects(RDF.type, OWL.Ontology)
        ),
        "version_iris": values(graph, OWL.versionIRI),
        "version_info": values(graph, OWL.versionInfo),
        "declared_licenses": values(graph, DCTERMS.license),
        "license_verification": "pending",
        "imports": values(graph, OWL.imports)
    }

    manifest["ontologies"].append(entry)
    print(f"{filename}: {len(graph)} triples")

output = root / "manifest.json"
output.write_text(
    json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8"
)

print(f"Manifest created: {output}")