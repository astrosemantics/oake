import hashlib
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

from rdflib import Graph

ROOT = Path(__file__).resolve().parent

manifest = json.loads(
    (ROOT / "manifest.json").read_text(encoding="utf-8")
)

errors = []
merged = Graph()

for entry in manifest["files"]:
    path = ROOT / entry["filename"]

    try:
        if path.exists():
            data = path.read_bytes()
            source = "LOCAL"
        else:
            request = Request(
                entry["source_url"],
                headers={
                    "Accept": "text/turtle",
                    "User-Agent": "OAKE-audit-167",
                },
            )

            with urlopen(request, timeout=60) as response:
                data = response.read()

            source = "DOWNLOAD"

        checksum = hashlib.sha256(data).hexdigest()

        if checksum.lower() != entry["sha256"].lower():
            raise ValueError("SHA-256 mismatch")

        graph = Graph().parse(
            data=data.decode("utf-8"),
            format="turtle",
        )

        if len(graph) != entry["triple_count"]:
            raise ValueError("Triple count mismatch")

        if not path.exists():
            path.write_bytes(data)

        for triple in graph:
            merged.add(triple)

        print(
            f"[OK] {path.name}: "
            f"{len(graph)} triples ({source})"
        )

    except Exception as exc:
        errors.append(f"{path.name}: {exc}")
        print(f"[ERROR] {path.name}: {exc}")

expected = manifest["summary"]["unique_triples"]

if len(merged) != expected:
    errors.append("Merged graph triple count mismatch")

print(f"\nTotal unique triples: {len(merged)}")
print(f"Expected: {expected}")
print(f"Errors: {len(errors)}")

if errors:
    sys.exit(1)

print("Reference corpus successfully verified.")