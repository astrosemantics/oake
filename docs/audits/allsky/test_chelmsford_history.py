"""OAKE #167 T14.2. Read-only integration test, run directly with Python.
Loads T14.1, the inventory, OAKE core and the 12 pinned SOSA/SSN modules.
PROV and TIME terms are queried directly. Their ontologies are not loaded.
"""
import csv
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from rdflib import Graph, Namespace, Literal, RDF, OWL, XSD
from owlrl import OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
prior = run_path(str(ROOT / "test_chelmsford_identity.py"))
X, require = prior["X"], prior["require"]
T = Namespace("http://www.w3.org/2006/time#")
P = Namespace("http://www.w3.org/ns/prov#")
O = Namespace("https://w3id.org/astrosemantics/oake/")
PREFIX = f"PREFIX ex: <{X}> PREFIX prov: <{P}> PREFIX time: <{T}> "
CLAIMS = {
    X.firstUse: (X.InitialOperation, "005", "around February 2015", "approximate month"),
    X.fullTimeUse: (X.FullTimeUseBegan, "006", "2015-06-25", "day"),
    X.replacement: (X.EquipmentReplacement, "017", "October 2026", "month"),
    X.dewFault: (X.DewControlFailure, "056", "Failed", "not specified"),
    X.domeFault: (X.CrackedDome, "057", "Cracked", "not specified"),
    X.captureReport: (X.CaptureDespiteFaults, "058", "Still capturing images", "not specified"),
    X.transitionReport: (X.NoSignificantInterruptionReported, "055",
                         "No significant interruption reported", "not specified"),
}


def inventory(g):
    prior["evidence"](g)
    with (ROOT / "chelmsford-skies-inventory.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    for node, (kind, code, value, precision) in CLAIMS.items():
        key = "CS-" + code
        row = rows[key]
        require((node, RDF.type, kind) in g and set(g.objects(node, X.evidence)) == {Literal(key)}, key)
        require((row["value"], row["temporal_precision"]) == (value, precision), key)
    for code in g.objects(None, X.evidence):
        row = rows[str(code)]
        require(row["evidence_status"] == "operator-confirmed" and row["source_locator"], str(code))


def validate(g):
    require(prior["identity"](g), "T14.1 identity changed")
    def rows(query):
        return {tuple(row) for row in g.query(PREFIX + query)}
    pairs = rows("""SELECT ?record ?state ?system WHERE {
        ?record a ex:ConfigurationRecord ; ex:describesState ?state .
        ?state a ex:SystemState ; prov:specializationOf ?system .
    }""")
    require(pairs == {(X.mk1Record, X.mk1State, X.system),
                      (X.mk2Record, X.mk2State, X.system)}, "states")
    order = rows("""SELECT ?old ?new WHERE {
        ex:replacement ex:previousState ?old ; ex:nextState ?new .
    }""")
    require(order == {(X.mk1State, X.mk2State)}, "succession")
    for node in (X.firstUse, X.fullTimeUse, X.dewFault, X.domeFault, X.captureReport):
        require(set(g.objects(node, X.context)) == {X.mk1State}, "context")
    require(set(g.objects(X.captureReport, X.reportedFault)) == {X.dewFault, X.domeFault}, "faults")
    require(set(g.objects(X.transitionReport, X.about)) == {X.replacement}, "report")
    # Exact expected temporal footprint for this finite evidence snapshot.
    allowed = {
        (X.firstUse, X.approximateMonth, Literal("2015-02", datatype=XSD.gYearMonth)),
        (X.fullTimeUse, T.hasTime, X.fullTimeDate),
        (X.fullTimeDate, T.inXSDDate, Literal("2015-06-25", datatype=XSD.date)),
        (X.replacement, T.hasTime, X.replacementMonth),
        (X.replacementMonth, T.inXSDgYearMonth, Literal("2026-10", datatype=XSD.gYearMonth)),
    }
    temporal = {(s,p,o) for s,p,o in g if str(s).startswith(str(X)) and
                (str(p).startswith(str(T)) or p in (X.approximateMonth, O.validDuring,
                 P.startedAtTime, P.endedAtTime, X.continuousAcquisition, X.downtimeSeconds))}
    require(temporal == allowed, "time or continuity overclaim")
    for node in (X.mk1State, X.mk2State, X.mk1Record, X.mk2Record):
        require(not (set(g.objects(node, OWL.sameAs)) - {node}), "identity merge")
    for record in (X.mk1Record, X.mk2Record):
        require(not any(g.objects(record, P.specializationOf)), "record as physical state")


def main():
    g = Graph()
    for part in ("identity", "history"):
        g.parse(ROOT / f"chelmsford-skies-{part}.ttl", format="turtle")
    inventory(g)
    validate(g)
    print("Explicit graph: PASS. Identity preserved, two states, seven inventory claims checked.")
    day = Literal("2026-10-01", datatype=XSD.date)
    cases = [
        (X.firstUse, T.inXSDDate, Literal("2015-02-01", datatype=XSD.date)),
        (X.replacementMonth, T.inXSDDate, day),
        (X.dewFault, T.inXSDDate, day),
        (X.domeFault, T.inXSDDate, day),
        (X.mk1Record, O.validDuring, X.fullTimeDate),
        (X.mk1State, T.hasEnd, X.replacementMonth),
        (X.transitionReport, X.downtimeSeconds, Literal(0)),
        (X.transitionReport, X.continuousAcquisition, Literal(True)),
        (X.replacement, X.nextState, X.mk1State),
        (X.mk1Record, P.specializationOf, X.system),
    ]
    for triple in cases:
        trial = g + Graph()
        trial.add(triple)
        try:
            validate(trial)
        except AssertionError:
            continue
        raise AssertionError(f"Missed mutation: {triple}")
    print(f"Negative controls: {len(cases)}/{len(cases)}")
    files = sorted((ROOT / "reference-ontologies" / "sosa-ssn-2023").glob("*.ttl"))
    pin = sha256("".join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()
    require(len(files) == 12 and pin == prior["PIN"], "SOSA/SSN snapshot mismatch")
    for path in files + [ROOT.parents[2] / "ontology" / "oake.ttl"]:
        g.parse(path, format="turtle")
    engine = OWLRL_Semantics(g, False, False, False)
    engine.closure()
    require(not engine.error_messages, str(engine.error_messages))
    validate(g)
    print("T14.2 PASS. OWL-RL: OAKE + SOSA/SSN 2023. Exact validity and downtime unknown.")


if __name__ == "__main__":
    main()
