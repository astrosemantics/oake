"""T14.5. Private snapshot converter. Run directly to print Turtle.
--fetch restores the ignored input only when absent and byte-identical.
No image or video is fetched. This mapping is scoped to J1, schema 1.
"""
import argparse
import json
import re
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from rdflib import Graph, Namespace, Literal, RDF, URIRef, XSD
from rdflib.namespace import DCTERMS as D

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "nightly-source" / "2026-12-29.json"
URL = "https://chelmsfordskies.co.uk/api/nightly/night/2026-12-29"
PIN = "bc5af296abf4063da9aa6e7b5fc7b4ad84b62f2daac1d47c8ad0b5f0150ad72c"
X = Namespace("https://example.org/oake/audit167/chelmsford/")
P = Namespace("http://www.w3.org/ns/prov#")
N = Namespace(str(X) + "night/2026-12-29/main/r179/")
REPORT = N.report


def load(fetch=False):
    if not SOURCE.exists() and fetch:
        with urlopen(URL, timeout=30) as response:
            raw = response.read(1000000)
        if sha256(raw).hexdigest() != PIN:
            raise ValueError("Remote response changed. Do not silently update J1.")
        with SOURCE.open("xb") as file:
            file.write(raw)
    if not SOURCE.exists():
        raise FileNotFoundError("Restore J1 from the review ZIP or run chelmsford_nightly.py --fetch")
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("J1 byte mismatch")
    return json.loads(raw)


def digest(value):
    if not re.fullmatch("[0-9a-f]{64}", value):
        raise ValueError("Malformed publisher digest")
    return Literal(value)


def utc(value):
    from datetime import datetime
    if not value.endswith("Z") or "T" not in value:
        raise ValueError("Expected UTC timestamp")
    return Literal(datetime.fromisoformat(value), datatype=XSD.dateTime)


def convert(doc):
    night = doc["night"]
    if (doc["resource"], doc["schema_version"], doc["revision"], night["day_date"],
            night["camera"]) != ("nightly_latest", 1, 179, "2026-12-29", "main"):
        raise ValueError("Outside J1 mapping scope")
    g = Graph()
    for prefix, ns in [("ex", X), ("j1", N), ("prov", P), ("dct", D)]:
        g.bind(prefix, ns)

    def put(s, p, o):
        g.add((s, p, o if isinstance(o, (URIRef, Literal)) else Literal(o)))

    # PROV derivation concerns our RDF report, not any processing pipeline.
    put(REPORT, RDF.type, P.Entity)
    put(REPORT, X.about, X.station)
    put(REPORT, P.wasDerivedFrom, N.response)
    put(N.response, RDF.type, P.Entity)
    put(N.response, D.source, URIRef(URL))
    put(N.response, X.responseSha256, digest(PIN))
    put(N.response, X.schemaVersion, doc["schema_version"])
    put(N.response, X.revision, doc["revision"])
    put(N.response, X.baseRevision, doc["base_revision"])
    put(N.response, P.generatedAtTime, utc(doc["generated_utc"]))
    put(REPORT, X.cameraKey, night["camera"])
    put(REPORT, X.dayDate, Literal(night["day_date"], datatype=XSD.date))
    put(REPORT, X.closedUTC, utc(night["closed_utc"]))
    coverage, summary = night["coverage"], night["summary"]
    put(REPORT, X.coverageKind, coverage["kind"])
    put(REPORT, X.firstRecordedUTC, utc(coverage["first_recorded_utc"]))
    put(REPORT, X.lastRecordedUTC, utc(coverage["last_recorded_utc"]))
    put(REPORT, X.summaryRevision, summary["revision"])
    put(REPORT, X.summaryFrozenUTC, utc(summary["frozen_utc"]))
    put(REPORT, X.lateRows, summary["late_rows"])
    for key, entry in sorted(doc["products"].items()):
        if not re.fullmatch("[a-z_]+", key):
            raise ValueError("Unexpected product key")
        slot = N[key]
        put(REPORT, X.productEntry, slot)
        put(slot, X.productKey, key)
        put(slot, X.status, entry["status"])
        if entry["reason"] is not None:
            put(slot, X.reason, entry["reason"])
        if entry["status"] != "available":
            if entry["status"] != "not_produced" or any(
                    entry[k] is not None for k in ("media", "generated_utc", "revision")):
                raise ValueError("Unrecognised status or inconsistent absent product")
            continue
        if not entry["media"] or type(entry["revision"]) is not int:
            raise ValueError("Missing media or product revision")
        product = N[f"{key}/r{entry['revision']}"]
        put(slot, X.product, product)
        put(product, RDF.type, P.Entity)
        put(product, X.revision, entry["revision"])
        put(product, P.generatedAtTime, utc(entry["generated_utc"]))
        for role, media in sorted(entry["media"].items()):
            if role not in ("image", "poster", "video"):
                raise ValueError("Unrecognised media role")
            item = URIRef(f"{product}/{role}")
            put(product, X.mediaEntry, item)
            put(item, X.mediaRole, role)
            put(item, D.format, media["content_type"])
            put(item, X.reportedSha256, digest(media["sha256"]))
            if "derived_from" in media:
                # A matching source digest is evidence, not a verified activity.
                put(item, X.reportedSourceDigest, digest(media["derived_from"]))
            if "fps" in media:
                put(item, X.playbackFPS, media["fps"])
    return g


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    graph = convert(load(args.fetch))
    if args.fetch:
        print("Verified local J1")
    else:
        print(graph.serialize(format="turtle"))
