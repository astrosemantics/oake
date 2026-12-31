"""T14.1: local E3 pilot. No network, ontology edits or deployment assumptions.
Run directly from docs/audits/allsky or the repository root.
The checks concern a finite review graph, not global OWL cardinalities.
"""
import csv
from hashlib import sha256
from pathlib import Path
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, URIRef
from rdflib.namespace import DCTERMS
from owlrl import OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
X = Namespace("https://example.org/oake/audit167/chelmsford/")
S = Namespace("http://www.w3.org/ns/sosa/")
PIN = "4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43"
ROLES = {
    X.station: (X.ObservingStation, "001 052"),
    X.system: (S.System, "053"),
    X.mk1Record: (X.ConfigurationRecord, "001 053 008"),
    X.mk2Record: (X.ConfigurationRecord, "001 053 021 054"),
    X.mono: (S.Sensor, "008"),
    X.colour: (S.Sensor, "021"),
    X.newMast: (S.Platform, "054"),
}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def evidence(g):
    with (ROOT / "chelmsford-skies-inventory.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    index = {r["id"]: r for r in rows}
    require(len(index) == len(rows), "Duplicate inventory IDs")
    for subject, (kind, codes) in ROLES.items():
        ids = {"CS-" + code for code in codes.split()}
        require((subject, RDF.type, kind) in g, f"Missing type for {subject}")
        require(set(g.objects(subject, X.evidence)) == {Literal(i) for i in ids}, str(subject))
        for key in ids:
            row = index[key]
            require(row["evidence_status"] == "operator-confirmed" and
                    row["source_locator"].startswith("https://github.com/AllskyTeam/allsky/discussions/5828#discussioncomment-"), key)
        if subject in (X.station, X.system):
            require(set(g.objects(subject, DCTERMS.source)) ==
                    {URIRef(index[i]["source_locator"]) for i in ids}, "Source mismatch")
    for subject, key in [(X.station, "052"), (X.mono, "008"), (X.colour, "021"), (X.newMast, "054")]:
        require(set(g.objects(subject, RDFS.label)) ==
                {Literal(index["CS-" + key]["value"])}, f"Check label for {subject}")


def identity(g):
    result = set(tuple(row) for row in g.query(f"""
    PREFIX ex: <{X}>
    SELECT ?record ?station ?system ?camera ?support WHERE {{
      ?record a ex:ConfigurationRecord .
      OPTIONAL {{ ?record ex:atStation ?station }}
      OPTIONAL {{ ?record ex:describesSystem ?system }}
      OPTIONAL {{ ?record ex:recordsCamera ?camera }}
      OPTIONAL {{ ?record ex:recordsSupport ?support }}
    }}"""))
    if result != {(X.mk1Record, X.station, X.system, X.mono, None),
                  (X.mk2Record, X.station, X.system, X.colour, X.newMast)}:
        return False
    if set(g.subjects(RDF.type, X.ObservingStation)) != {X.station}:
        return False
    if (X.station, RDF.type, S.Platform) in g:
        return False
    for node in ROLES:
        if (node, RDF.type, S.Deployment) in g:
            return False
        for other in set(g.objects(node, OWL.sameAs)) | set(g.subjects(OWL.sameAs, node)):
            if node != other:
                return False
    return True


def main():
    data = Graph().parse(ROOT / "chelmsford-skies-identity.ttl", format="turtle")
    require(set(data.subjects()) == set(ROLES), "Unexpected subject")
    evidence(data)
    require(identity(data), "Explicit graph mismatch")
    print("Inventory and explicit SPARQL: PASS (one station, one system, two camera records)")
    for label, p, obj in [
        ("split station", X.atStation, X.otherStation),
        ("split system", X.describesSystem, X.otherSystem),
        ("reused camera", X.recordsCamera, X.mono),
        ("station as support", X.recordsSupport, X.station),
        ("missing system", X.describesSystem, None),
    ]:
        trial = data + Graph()
        trial.remove((X.mk2Record, p, None))
        if obj is not None:
            trial.add((X.mk2Record, p, obj))
        require(not identity(trial), "Undetected mutation: " + label)
    print("Negative controls: 5/5")
    paths = sorted((ROOT / "reference-ontologies" / "sosa-ssn-2023").glob("*.ttl"))
    digest = sha256("".join(sha256(f.read_bytes()).hexdigest() for f in paths).encode()).hexdigest()
    require(len(paths) == 12 and digest == PIN, "Check local SOSA/SSN snapshot")
    g = Graph()
    for path in paths:
        g.parse(path, format="turtle")
    require(len(g) == 1993, "Unexpected SOSA/SSN size")
    g.parse(ROOT.parents[2] / "ontology" / "oake.ttl", format="turtle")
    g += data
    engine = OWLRL_Semantics(g, False, False, False)
    engine.closure()
    require(not engine.error_messages, str(engine.error_messages))
    require(identity(g), "Inferred graph mismatch")
    require((X.newMast, RDF.type, S.Asset) in g, "Missing Platform to Asset inference")
    require(all((c, RDF.type, S.System) in g for c in (X.mono, X.colour)), "Missing Sensor to System inference")
    print("OWL-RL: PASS (SOSA/SSN 2023 + OAKE, no diagnostics)")
    print("T14.1 PASS. One continuing system in the record role. Cameras also infer as systems.")


if __name__ == "__main__":
    main()
