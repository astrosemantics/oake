"""T14.3. Run directly. Offline review of a finite snapshot, without SHACL.
Compare the same application data with and without SAREF schema axioms.
Dual capability assertions are local editorial choices, not global mappings.
"""
import csv
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from rdflib import Graph, Namespace, Literal, RDF, OWL, RDFS, URIRef
from rdflib.namespace import DCTERMS
from owlrl import OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
history = run_path(str(ROOT / "test_chelmsford_history.py"))
first = history["prior"]
X, S, check = first["X"], first["S"], first["require"]
A = Namespace("https://saref.etsi.org/core/")
REF = ROOT / "reference-ontologies"
PIN = "d3d859e57c7a07558a8c674868eb37a5f529636876ac7f4b26c140b2bedb218a"
REPORT = X.environmentReport
W = X.weatherStation
SENSORS = {
    X.outdoorProbe: ("061", "external air temperature and relative humidity",
                     {X.outdoorTemperature, X.outdoorRelativeHumidity}),
    X.rainDetector: ("062", "rain detection", {X.rainPresence}),
    X.pressureProbe: ("063", "atmospheric pressure", {X.atmosphericPressure}),
    X.enclosureProbe: ("064", "camera enclosure temperature and humidity",
                       {X.enclosureTemperature, X.enclosureHumidity}),
}
WEATHER = {X.rainfall, X.wind}
PAIRS = {(s, p) for s, (_, _, values) in SENSORS.items() for p in values}
CONTEXT = {(p, X.outdoorAir) for p in SENSORS[X.outdoorProbe][2]} | {
    (p, X.enclosureInterior) for p in SENSORS[X.enclosureProbe][2]}


def evidence(g):
    with (ROOT / "chelmsford-skies-inventory.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    for node, (code, value, _) in {**SENSORS, W: ("065", "rainfall and wind", WEATHER)}.items():
        key = "CS-" + code
        r = rows[key]
        check(r["value"] == value and r["evidence_status"] == "operator-confirmed"
              and r["source_code"] == "P2", key)
        check(set(g.objects(node, X.evidence)) == {Literal(key)}, key)
        check(set(g.objects(REPORT, DCTERMS.source)) == {URIRef(r["source_locator"])}, key)
        field = RDFS.label if node == W else A.hasModel
        check(set(g.objects(node, field)) == {Literal(r["entity_label"])}, key)


def validate(g):
    def exact(s, p, expected):
        check(set(g.objects(s, p)) == expected, f"Unexpected {p} for {s}")
    exact(REPORT, X.about, {X.station})
    exact(REPORT, X.reportsSensor, set(SENSORS))
    exact(REPORT, X.reportsSeparateStation, {W})
    query = f"""SELECT DISTINCT ?sensor ?property WHERE {{
      <{REPORT}> <{X.reportsSensor}> ?sensor .
      ?sensor a <{S.Sensor}> ; <{S.observes}> ?property .
      ?property a <{S.Property}> .
    }}"""
    check({tuple(r) for r in g.query(query)} == PAIRS, "Capability query")
    for s, (_, _, props) in SENSORS.items():
        check((s, RDF.type, A.Sensor) in g, "SAREF sensor")
        for p in (S.observes, A.observes):
            exact(s, p, props)
    for p in {p for _, p in PAIRS} | WEATHER:
        exact(p, S.isPropertyOf, {f for prop, f in CONTEXT if prop == p})
        check((p, RDF.type, S.Property) in g, "Missing property")
    exact(X.outdoorProbe, X.reportedContext, {Literal("Stevenson screen")})
    exact(X.pressureProbe, X.reportedContext, {Literal("Internal observatory monitor")})
    exact(W, S.forProperty, WEATHER)
    check((W, RDF.type, S.System) in g and (W, RDF.type, S.Sensor) not in g, "Weather role")
    for p in (S.observes, A.observes, A.hasModel):
        exact(W, p, set())
    for s in (X.station, X.system, X.mk2State):
        for p in (S.hasSubSystem, S.hosts, DCTERMS.hasPart):
            check((s, p, W) not in g, "Netatmo composition")
    for s, p, o in g:
        if not str(s).startswith(str(X)):
            continue
        check(not (p == OWL.sameAs and s != o), "Unexpected merge")
        check(not (p == RDF.type and o in (S.Observation, S.Deployment, A.Measurement)),
              "Invented observation or deployment")
        check(p not in (S.madeObservation, S.hasResult, S.hasSimpleResult, S.resultTime),
              "Invented execution or result")


def main():
    g = Graph()
    for part in ("identity", "history", "environment"):
        g.parse(ROOT / f"chelmsford-skies-{part}.ttl", format="turtle")
    history["inventory"](g)
    history["validate"](g)
    evidence(g)
    validate(g)
    print("Explicit SPARQL PASS: 4 sensor roles, 6 property links, 2 separate weather properties.")
    bad = [
        (X.rainDetector, S.observes, X.rainfall),
        (X.outdoorTemperature, S.isPropertyOf, X.enclosureInterior),
        (X.enclosureProbe, A.observes, X.outdoorRelativeHumidity),
        (X.pressureProbe, S.observes, X.outdoorTemperature),
        (X.system, S.hasSubSystem, W),
        (W, RDF.type, S.Sensor),
        (W, A.hasModel, Literal("unknown replacement")),
        (X.fake, RDF.type, S.Observation),
        (X.rainDetector, S.hasSimpleResult, Literal(True)),
        (X.outdoorProbe, OWL.sameAs, X.enclosureProbe),
    ]
    for triple in bad:
        trial = g + Graph()
        trial.add(triple)
        try:
            validate(trial)
        except AssertionError:
            continue
        raise AssertionError(f"Undetected mutation {triple}")
    print(f"Negative controls: {len(bad)}/{len(bad)}")
    modules = sorted((REF / "sosa-ssn-2023").glob("*.ttl"))
    pin = sha256("".join(sha256(f.read_bytes()).hexdigest() for f in modules).encode()).hexdigest()
    check(len(modules) == 12 and pin == first["PIN"], "SOSA/SSN snapshot mismatch")
    saref = REF / "saref.ttl"
    check(sha256(saref.read_bytes()).hexdigest() == PIN, "SAREF snapshot mismatch")
    for f in modules + [ROOT.parents[2] / "ontology" / "oake.ttl"]:
        g.parse(f, format="turtle")
    for enabled in (False, True):
        inferred = g + Graph()
        if enabled:
            inferred.parse(saref, format="turtle")
        engine = OWLRL_Semantics(inferred, False, False, False)
        engine.closure()
        check(not engine.error_messages, str(engine.error_messages))
        validate(inferred)
        history["validate"](inferred)
        for s, p in PAIRS:
            check((s, S.forProperty, p) in inferred and (p, S.isObservedBy, s) in inferred,
                  "SOSA inference")
            check(((s, RDF.type, A.Device) in inferred) == enabled, "SAREF device type")
            check(((p, A.isObservedBy, s) in inferred) == enabled, "SAREF inverse")
        print(f"OWL-RL PASS: SAREF schema={enabled}, diagnostics=0, T14.1+2 preserved.")
    print("T14.3 PASS. Reported capabilities only. No observation instances validated.")


if __name__ == "__main__":
    main()
