import argparse
import hashlib
import json
from urllib.request import Request, urlopen
from generate_manifest import ROOT, build
from rdflib import Graph

parser = argparse.ArgumentParser()
parser.add_argument("--remote", action="store_true", help="Verify remote bytes even when local files exist")
args = parser.parse_args()
manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
for entry in manifest["files"]:
    path = ROOT / entry["filename"]
    remote = args.remote or not path.exists()
    if remote:
        request = Request(entry["source_url"], headers={"Accept": entry["accept"], "User-Agent": "OAKE-audit-167"})
        with urlopen(request, timeout=60) as response:
            data = response.read()
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest().lower() != entry["sha256"].lower():
        raise SystemExit(f"SHA-256 mismatch: {path.name}; no overwrite")
    if len(data) != entry["byte_count"] or len(Graph().parse(data=data, format=entry["format"], publicID=entry["source_url"])) != entry["triple_count"]:
        raise SystemExit(f"Size or triple count mismatch: {path.name}")
    if not path.exists():
        path.write_bytes(data)
    print(f"[OK] {path.name}: {entry['triple_count']} triples ({'DOWNLOAD' if remote else 'LOCAL'})")
if build() != manifest:
    raise SystemExit("Local manifest or parent dependency mismatch")
print(json.dumps(manifest["summary"], indent=2))
print("Reference corpus successfully verified.")
