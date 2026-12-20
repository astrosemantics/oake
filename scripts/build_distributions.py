"""Build RDF distributions from OAKE sources without changing their semantics."""
import argparse
from pathlib import Path

from rdflib import Graph, OWL, RDF, URIRef
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY = URIRef("https://w3id.org/astrosemantics/oake/")
CORE = ROOT / "ontology/core/oake.ttl"
METADATA = ROOT / "ontology/metadata/oake-metadata.ttl"
FORMATS = {
    "ttl": "turtle",
    "rdf": "xml",
    "jsonld": "json-ld",
    "nt": "nt",
    "n3": "n3",
}


def selected_path(value, directory):
    path = (ROOT / value).resolve()
    base = (ROOT / directory).resolve()
    if not path.is_relative_to(base) or path.suffix != ".ttl" or not path.is_file():
        raise ValueError(f"Expected an existing Turtle file under {directory}: {value}")
    return path


def build(output, graphs=(), modules=()):
    merged = Graph()
    paths = [CORE, METADATA]
    paths += [selected_path(p, "ontology/modules") for p in modules]
    paths += [selected_path(p, "knowledge-graphs") for p in graphs]
    for path in dict.fromkeys(paths):
        source = Graph().parse(path, format="turtle")
        for prefix, namespace in source.namespaces():
            merged.bind(prefix, namespace, override=False)
        merged += source
        print(f"{path.relative_to(ROOT)}: {len(source)} triples")
    if set(merged.subjects(RDF.type, OWL.Ontology)) != {ONTOLOGY}:
        raise ValueError("Distribution must describe exactly one OAKE ontology IRI")
    for predicate in (OWL.versionIRI, OWL.versionInfo):
        if len(set(merged.objects(ONTOLOGY, predicate))) != 1:
            raise ValueError(f"Missing or conflicting {predicate}")
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    # Selected data or modules are explicit: never silently include examples or shapes.
    stem = "oake-selection" if graphs or modules else "oake"
    for extension, fmt in FORMATS.items():
        target = output / f"{stem}.{extension}"
        merged.serialize(destination=target, format=fmt, encoding="utf-8")
        restored = Graph().parse(target, format=fmt)
        if not isomorphic(merged, restored):
            raise ValueError(f"RDF round-trip mismatch: {target}")
        print(f"{target}: {len(restored)} triples (round-trip OK)")
    print("RDF serialization verified; OWL profile, reasoning and SHACL require separate checks.")
    return merged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--graph", action="append", default=[], help="Selected knowledge-graphs/ Turtle file; repeat as needed")
    parser.add_argument("--module", action="append", default=[], help="Selected ontology/modules/ Turtle file; repeat as needed")
    args = parser.parse_args()
    build(args.output, args.graph, args.module)


if __name__ == "__main__":
    main()
