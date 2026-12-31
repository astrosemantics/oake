import hashlib
import json
from pathlib import Path

from rdflib import Graph, RDF, OWL, DCTERMS

ROOT = Path(__file__).resolve().parent

COMMIT = "e6f4ed1e0575dcf781c68271760f2bb1f1f60854"

BASE_URL = (
    "https://raw.githubusercontent.com/w3c/sdw-sosa-ssn/"
    f"{COMMIT}/ssn/rdf/ontology/core"
)

manifest = {
    "manifest_version": 1,
    "edition": "SOSA/SSN 2023",
    "source_commit": COMMIT,
    "reference_document": (
        "https://www.w3.org/TR/2026/"
        "WD-vocab-ssn-2023-20261204/"
    ),
    "snapshot_status": "working_draft_repository_snapshot",
    "published_draft_equivalence": "pending_verification",
    "license_verification": "pending",
    "files": [],
}

merged = Graph()

for path in sorted(ROOT.glob("*.ttl")):
    graph = Graph().parse(path, format="turtle")

    entry = {
        "filename": path.name,
        "source_url": f"{BASE_URL}/{path.name}",
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "triple_count": len(graph),
        "ontology_iris": sorted(
            str(v) for v in graph.subjects(RDF.type, OWL.Ontology)
        ),
        "version_iris": sorted(
            {str(v) for v in graph.objects(None, OWL.versionIRI)}
        ),
        "version_info": sorted(
            {str(v) for v in graph.objects(None, OWL.versionInfo)}
        ),
        "licenses": sorted(
            {str(v) for v in graph.objects(None, DCTERMS.license)}
        ),
        "imports": sorted(
            {str(v) for v in graph.objects(None, OWL.imports)}
        ),
    }

    manifest["files"].append(entry)

    for triple in graph:
        merged.add(triple)

    print(f"[OK] {path.name}: {len(graph)} triples")

declared = set(merged.subjects(RDF.type, OWL.Ontology))
imported = set(merged.objects(None, OWL.imports))

manifest["summary"] = {
    "file_count": len(manifest["files"]),
    "unique_triples": len(merged),
    "declared_ontologies": len(declared),
    "imported_ontologies": len(imported),
    "unresolved_imports": sorted(str(v) for v in imported - declared),
}

output = ROOT / "manifest.json"

output.write_text(
    json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)

print(json.dumps(manifest["summary"], indent=2))
print(f"Manifest written: {output}")