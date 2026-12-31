import hashlib
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

from rdflib import Graph

root = Path(__file__).resolve().parent
manifest = json.loads(
    (root / "manifest.json").read_text(encoding="utf-8")
)

errors = 0

for entry in manifest["ontologies"]:
    filename = entry["filename"]
    path = root / filename
    expected = entry["sha256"].lower()

    try:
        if path.exists():
            data = path.read_bytes()
            status = "LOCAL"
        else:
            request = Request(
                entry["source_url"],
                headers={
                    "Accept": entry["accept"],
                    "User-Agent": "OAKE-audit-167/1.0"
                }
            )

            with urlopen(request, timeout=60) as response:
                data = response.read()

            status = "DOWNLOADED"

        actual = hashlib.sha256(data).hexdigest()

        if actual != expected:
            raise ValueError(
                f"SHA-256 mismatch\n"
                f"  Expected: {expected}\n"
                f"  Actual:   {actual}"
            )

        graph = Graph()
        graph.parse(data=data, format="turtle")

        if len(graph) != entry["triple_count"]:
            raise ValueError("Triple count mismatch")

        if not path.exists():
            path.write_bytes(data)

        print(f"[OK] {filename}: {status}, {len(graph)} triples")

    except Exception as exc:
        errors += 1
        print(f"[ERROR] {filename}: {exc}")

if errors:
    print(f"\nVerification failed: {errors} error(s)")
    sys.exit(1)

print("\nAll reference ontologies verified successfully.")