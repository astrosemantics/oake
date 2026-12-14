#!/usr/bin/env python3
"""Publish versioned OAKE RDF distributions."""

from pathlib import Path
from urllib.request import urlopen
import subprocess
import shutil
import re

from rdflib import Graph
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "_site"

FORMATS = {
    "owl": "xml",
    "jsonld": "json-ld",
    "nt": "nt",
    "n3": "n3",
}

ALIASES = {
    "xml": "owl",
    "json": "jsonld",
    "txt": "nt",
}


def get_source(tag):
    if tag == "v0.1.0":
        url = (
            "https://github.com/astrosemantics/oake/"
            "releases/download/v0.1.0/oake.ttl"
        )
        with urlopen(url, timeout=60) as response:
            return response.read()

    return subprocess.check_output(
        ["git", "show", f"{tag}:dist/oake.ttl"],
        cwd=ROOT,
    )


def main():
    tags = subprocess.check_output(
        ["git", "tag", "--list"],
        cwd=ROOT,
        text=True,
    ).splitlines()

    for tag in tags:
        if not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
            continue

        version = tag[1:]
        target = OUTPUT / version
        target.mkdir(parents=True, exist_ok=True)

        source = get_source(tag)
        graph = Graph().parse(
            data=source.decode("utf-8-sig"),
            format="turtle",
        )

        (target / "ontology.ttl").write_bytes(source)

        for ext, fmt in FORMATS.items():
            path = target / f"ontology.{ext}"
            graph.serialize(
                destination=str(path),
                format=fmt,
                encoding="utf-8",
            )

            check = Graph().parse(
                location=str(path),
                format=fmt,
            )

            if not isomorphic(graph, check):
                raise ValueError(f"RDF mismatch: {path}")

        for alias, original in ALIASES.items():
            shutil.copyfile(
                target / f"ontology.{original}",
                target / f"ontology.{alias}",
            )

        print(f"{version}: 8 RDF files, "
              f"{len(graph)} triples — OK")


if __name__ == "__main__":
    main()
