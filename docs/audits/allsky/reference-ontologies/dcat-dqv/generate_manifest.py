import hashlib
import json
from pathlib import Path
from rdflib import Graph, RDF, OWL, DCTERMS

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "dcat.ttl": ("https://www.w3.org/ns/dcat3.ttl", "turtle"),
    "dqv.ttl": ("https://www.w3.org/ns/dqv", "turtle"),
    "skos.rdf": ("https://www.w3.org/2004/02/skos/core", "xml"),
    "data-cube.ttl": ("https://purl.org/linked-data/cube", "turtle"),
    "rdfs.ttl": ("https://www.w3.org/2000/01/rdf-schema", "turtle"),
}

def describe(path, url, fmt):
    data = path.read_bytes()
    graph = Graph().parse(data=data, format=fmt, publicID=url)
    entry = dict(filename=path.name, source_url=url, format=fmt,
                 accept="text/turtle", sha256=hashlib.sha256(data).hexdigest(),
                 byte_count=len(data), triple_count=len(graph),
                 ontology_iris=sorted(set(map(str, graph.subjects(RDF.type, OWL.Ontology)))),
                 version_iris=sorted(set(map(str, graph.objects(None, OWL.versionIRI)))),
                 version_info=sorted(set(map(str, graph.objects(None, OWL.versionInfo)))),
                 licenses=sorted(set(map(str, graph.objects(None, DCTERMS.license)))),
                 imports=sorted(set(map(str, graph.objects(None, OWL.imports)))))
    return entry, graph

def build():
    merged = Graph()
    files = []
    for name, (url, fmt) in sorted(SOURCES.items()):
        entry, graph = describe(ROOT / name, url, fmt)
        files.append(entry)
        merged += graph
    dependencies = []
    parent = json.loads((ROOT.parent / "manifest.json").read_text(encoding="utf-8"))
    declared = set(merged.subjects(RDF.type, OWL.Ontology))
    for name in ("dcterms.ttl", "prov-o.ttl"):
        pin = next(e for e in parent["ontologies"] if e["filename"] == name)
        entry, graph = describe(ROOT.parent / name, pin["source_url"], "turtle")
        if entry["sha256"].lower() != pin["sha256"].lower():
            raise ValueError(f"Parent checksum mismatch: {name}")
        dependencies.append(entry)
        declared.update(graph.subjects(RDF.type, OWL.Ontology))
    imported = set(merged.objects(None, OWL.imports))
    return dict(manifest_version=1, edition="DCAT 3 / DQV reference snapshot",
                snapshot_date="2027-01-01", license_verification="pending",
                files=files, parent_dependencies=dependencies,
                summary=dict(file_count=len(files), unique_triples=len(merged),
                    declared_ontologies=len(set(merged.subjects(RDF.type, OWL.Ontology))),
                    imported_ontologies=len(imported),
                    unresolved_imports=sorted(map(str, imported-declared))))

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Explicitly regenerate snapshot manifest")
    args = parser.parse_args()
    manifest = build()
    path = ROOT / "manifest.json"
    if args.write:
        path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    elif json.loads(path.read_text(encoding="utf-8")) != manifest:
        raise SystemExit("Manifest mismatch; investigate before regenerating")
    print(json.dumps(manifest["summary"], indent=2))
