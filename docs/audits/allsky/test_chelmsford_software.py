"""T14.4. Offline checks for the Chelmsford software evidence snapshot.
Run directly with RDFLib and owlrl. Uses the T14.1-3 scripts and fixtures.
Schema.org and DCT terms are queried directly without loading their schemas.
"""
import csv
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, URIRef
from rdflib.namespace import DCTERMS as D
from owlrl import OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
env = run_path(str(ROOT / "test_chelmsford_environment.py"))
history, first = env["history"], env["first"]
X, check, REF = env["X"], env["check"], env["REF"]
P = Namespace("http://www.w3.org/ns/prov#")
C = Namespace("https://schema.org/")
PROV_PIN = "7d203989f67b38bca572253942acc5a1bf24ce3ccfece16f072dcb4be2b79a96"
PRODUCTS = {X.ezInstall: X.ezPlanetary, X.blueInstall: X.blueIris,
            X.indiInstall: X.indiFork, X.thrInstall: X.thrMonitor}
PREFIX = f"PREFIX ex: <{X}> PREFIX schema: <{C}> PREFIX prov: <{P}> "


def evidence(software):
    with (ROOT / "chelmsford-skies-inventory.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    ids = {str(v) for v in software.objects(None, X.evidence)}
    expected = [10, 11, 12, *range(23, 31), 66, 67, 68, 71, 72, 73]
    check(ids == {f"CS-{i:03}" for i in expected}, "Evidence coverage changed")
    for key in ids:
        r = rows[key]
        check(r["evidence_status"] == "operator-confirmed" and r["source_locator"]
              and r["source_code"] in ("P1", "P2"), key)
    for s, p, key in [(X.ezPlanetary,C.name,10), (X.blueIris,C.name,11),
                      (X.computerModel,C.name,23), (X.debian13,C.name,24),
                      (X.controllers,X.platformFamily,28), (X.forkCode,C.codeRepository,68),
                      (X.localDatabase,X.timeConvention,72), (X.publishedMetadata,X.timeConvention,73)]:
        check([str(v) for v in software.objects(s, p)] == [rows[f"CS-{key:03}"]["value"]], str(s))


def validate(g):
    def exact(s, p, *values):
        check(set(g.objects(s, p)) == set(values), f"Unexpected {p} for {s}")

    def query(q):
        return {tuple(row) for row in g.query(PREFIX + q)}

    # Discovery must work without a release, a repository or a bounded interval.
    found = query("""SELECT ?record ?instance ?product WHERE {
      ?record ex:describesState/ex:usesSoftware ?instance .
      ?instance ex:instanceOf ?product . ?product a schema:SoftwareApplication .
    }""")
    check(found == {(X.mk1Record, X.ezInstall, X.ezPlanetary),
                    (X.mk1Record, X.blueInstall, X.blueIris),
                    (X.mk2Record, X.indiInstall, X.indiFork)}, "Historical software")
    runtime = query("""SELECT ?host ?os ?base WHERE {
      ex:mk2Record ex:describesState/ex:usesSoftware ?app .
      ?app ex:runsOn/schema:model/schema:name ?host ;
           ex:runsOn/ex:actualOS/schema:name ?os ;
           ex:instanceOf/prov:wasDerivedFrom/schema:name ?base .
    }""")
    check(runtime == {(Literal("Dell OptiPlex 3060 Micro"), Literal("Debian 13"),
                       Literal("INDI-AllSky"))}, "Runtime or lineage")
    for instance, product in PRODUCTS.items():
        exact(instance, X.instanceOf, product)
        check((instance, RDF.type, X.SoftwareInstance) in g, "Instance type")
        check((product, RDF.type, C.SoftwareApplication) in g, "Application type")
        exact(instance, X.runsOn, *([X.computer] if instance == X.indiInstall else []))
    exact(X.mk1State, X.usesSoftware, X.ezInstall, X.blueInstall)
    exact(X.mk2State, X.usesSoftware, X.indiInstall)
    exact(X.ezInstall, X.reportedRole, X.imageAcquisition)
    exact(X.blueInstall, X.reportedRole, X.recording, X.remoteViewing)
    exact(X.blueInstall, X.receivesLiveViewFrom, X.ezInstall)
    exact(X.indiInstall, X.reportedRole, X.imageAcquisition)
    exact(X.indiInstall, X.automaticControl, X.exposure, X.gain)
    exact(X.indiFork, X.sourceCode, X.forkCode)
    exact(X.indiFork, P.wasDerivedFrom, X.indiAllSky)
    exact(X.indiFork, D.hasPart, X.gainController)
    exact(X.gainController, X.addressesGainHandlingIn, X.qhySdk)
    exact(X.computer, X.actualOS, X.debian13)
    exact(X.mk2State, X.usesControllerGroup, X.controllers)
    exact(X.controllers, X.includesApplication, X.thrInstall)
    exact(X.controllers, X.reportedRole, X.dewControl, X.environmentalMonitoring)
    exact(X.thrInstall, X.integratesSensor, X.outdoorProbe, X.rainDetector)
    exact(X.controllers, X.usesProtocol, X.mqtt)
    exact(X.controllers, X.publishesTo, X.broker)
    exact(X.broker, X.runsOn, X.homeAssistantSystem)
    exact(X.localDatabase, X.databaseFor, X.indiInstall)
    exact(X.localDatabase, X.timeConvention, Literal("Local time"))
    exact(X.publishedMetadata, X.timeConvention, Literal("UTC"))
    for s, p, o in g:
        if not str(s).startswith(str(X)):
            continue
        check(p not in (C.softwareVersion, C.operatingSystem, X.installedCommit),
              "Unsupported version, compatibility or commit")
        check(not (p == OWL.sameAs and s != o), "Unexpected identity")
        check(not (p == RDF.type and o == P.Activity), "Invented execution")
        check(not (p == P.wasDerivedFrom and s in (X.forkCode, X.indiInstall)),
              "Unsupported repository parent or build")


def main():
    data = Graph()
    for part in ("identity", "history", "environment"):
        data.parse(ROOT / f"chelmsford-skies-{part}.ttl", format="turtle")
    software = Graph().parse(ROOT / "chelmsford-skies-software.ttl", format="turtle")
    evidence(software)
    data += software
    history["inventory"](data)
    env["evidence"](data)
    for test in (history["validate"], env["validate"], validate):
        test(data)
    print("Explicit PASS: 17 inventory IDs, historical software, runtime and telemetry.")
    trial = data + Graph()
    trial.remove((X.forkCode, C.codeRepository, None))
    validate(trial)
    print("Discovery without repository or deployed release: PASS")
    mutations = [
        (X.mk1State, X.usesSoftware, X.indiInstall),
        (X.ezInstall, X.runsOn, X.computer),
        (X.indiInstall, OWL.sameAs, X.forkCode),
        (X.indiFork, C.softwareVersion, Literal("unknown")),
        (X.indiInstall, X.installedCommit, Literal("HEAD")),
        (X.indiFork, C.operatingSystem, Literal("Debian 13")),
        (X.forkCode, P.wasDerivedFrom, X.indiAllSky),
        (X.thrInstall, X.integratesSensor, X.pressureProbe),
        (X.thrInstall, X.integratesSensor, X.weatherStation),
        (X.broker, X.runsOn, X.computer),
        (X.localDatabase, X.timeConvention, Literal("UTC")),
        (X.imageAcquisition, RDF.type, P.Activity),
    ]
    for triple in mutations:
        trial = data + Graph()
        trial.add(triple)
        try:
            validate(trial)
        except AssertionError:
            continue
        raise AssertionError(f"Undetected mutation {triple}")
    print(f"Negative controls: {len(mutations)}/{len(mutations)}")
    mods = sorted((REF / "sosa-ssn-2023").glob("*.ttl"))
    pin = sha256("".join(sha256(f.read_bytes()).hexdigest() for f in mods).encode()).hexdigest()
    check(len(mods) == 12 and pin == first["PIN"], "SOSA/SSN snapshot mismatch")
    for name, digest in [("saref.ttl", env["PIN"]), ("prov-o.ttl", PROV_PIN)]:
        path = REF / name
        check(sha256(path.read_bytes()).hexdigest() == digest, f"Check {name}")
        data.parse(path, format="turtle")
    for path in mods + [ROOT.parents[2] / "ontology" / "oake.ttl"]:
        data.parse(path, format="turtle")
    engine = OWLRL_Semantics(data, False, False, False)
    engine.closure()
    check(not engine.error_messages, str(engine.error_messages))
    for test in (history["validate"], env["validate"], validate):
        test(data)
    check((X.mk1State, P.alternateOf, X.system) in data, "Missing PROV-O inference")
    print("T14.4 PASS. OWL-RL: OAKE + SOSA/SSN 2023 + SAREF + PROV-O, diagnostics=0.")


if __name__ == "__main__":
    main()
