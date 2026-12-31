"""OAKE #167 T13.2e. Synthetic station identity probes, no file writes.

E1: station as a hosting facility, directly typed Platform.
E2: same pattern plus an experimental subclass of Platform.
E3: station role independent of hosting, via experimental atStation.
For E1/E2 BOTH facility and mount are assumed to host the instrument.
The two roles are separate resources in every fixture. No cardinality,
unique name assumption, truth of continuity or optimality is inferred.
Run directly with RDFLib 7.5.0 and owlrl 7.1.4.
"""
from pathlib import Path
from hashlib import sha256
from datetime import date
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL
from owlrl import OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
REF = ROOT / "reference-ontologies" / "sosa-ssn-2023"
S = Namespace("http://www.w3.org/ns/sosa/")
X = Namespace("https://example.org/oake/audit167/station/")
O = Namespace("https://w3id.org/astrosemantics/oake/")
T = Namespace("http://www.w3.org/2006/time#")
P = Namespace("http://www.w3.org/ns/prov#")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")
# Two deployment records per case. Years denote Jan 1, intervals [start,end).
# Columns: instrument, physical support, site, start, end.
A = ("cam1", "mast1", "site1", 2020, 2021)
CASES = {
    "camera": (A, ("cam2", "mast1", "site1", 2021, 2022)),
    "rebuild": (A, ("cam2", "mast2", "site1", 2021, 2022)),
    "move": (A, ("cam1", "mast1", "site2", 2021, 2022)),
    "restart": (A, ("cam1", "mast1", "site1", 2022, 2023)),
    "shared": (A, ("cam2", "mast1", "site1", 2020, 2021)),
    "parallel": (A, ("cam2", "mast2", "site1", 2020, 2021)),
}


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def references(full):
    files = sorted(REF.glob("*.ttl"))
    check(len(files) == 12, f"Expected 12 SOSA/SSN modules in {REF}")
    g = Graph()
    for path in files:
        g.parse(path, format="turtle")
    digest = sha256("".join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()
    check(digest == "4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43", "SOSA/SSN snapshot differs from #167")
    check(len(g) == 1993, "Unexpected reference graph size")
    check(not set(g.objects(None, OWL.imports)) - set(g.subjects(RDF.type, OWL.Ontology)),
          "Unresolved SOSA/SSN import")
    if not full:
        # Diagnostic ablation only. OWL imports are deliberately not followed.
        g = Graph()
        for path in files:
            if not path.name.endswith("-deprecated.ttl"):
                g.parse(path, format="turtle")
    core = ROOT.parents[2] / "ontology" / "oake.ttl"
    g.parse(core, format="turtle")
    print("Verified 12 SOSA/SSN modules (1993 triples). OAKE SHA256:", sha256(core.read_bytes()).hexdigest())
    return g


def expand(g):
    engine = OWLRL_Semantics(g, False, False, False)
    engine.closure()
    check(not engine.error_messages, str(engine.error_messages))
    aliases = [(a, b) for a, b in g.subject_objects(OWL.sameAs)
               if a != b and any(str(v).startswith(str(X)) for v in (a, b))]
    check(not aliases, f"Unexpected identities: {aliases}")


def space(model, case):
    return Namespace(f"{X}{model}/{case}/")


def fixture(model):
    g = Graph()
    if model != "E1":
        g.add((space(model, "schema").ObservingStation, RDF.type, OWL.Class))
    if model == "E2":
        g.add((space(model, "schema").ObservingStation, RDFS.subClassOf, S.Platform))
    for case, rows in CASES.items():
        n = space(model, case)
        g.add((n.station, RDF.type, S.Platform if model == "E1" else space(model, "schema").ObservingStation))
        for i, (camera, mount, site, start, end) in enumerate(rows):
            d, period = n[f"d{i}"], n[f"period{i}"]
            for triple in [
                (d, RDF.type, S.Deployment), (d, S.deployedSystem, n[camera]),
                (n[camera], RDF.type, S.Sensor), (d, S.deployedOnPlatform, n[mount]),
                (n[mount], RDF.type, S.Platform), (d, P.atLocation, n[site]),
                (n[site], RDF.type, GEO.Feature), (d, O.validDuring, period),
                (d, X.atStation if model == "E3" else S.deployedOnPlatform, n.station),
            ]:
                g.add(triple)
            for prop, year in [(T.hasBeginning, start), (T.hasEnd, end)]:
                instant = n[f"y{year}"]
                g.add((period, prop, instant))
                g.add((instant, T.inXSDDate, Literal(date(year, 1, 1))))
    # Two distinct stations on the same mast.
    n = space(model, "control")
    link = X.atStation if model == "E3" else S.deployedOnPlatform
    for i, station in enumerate((n.station, n.other)):
        d = n[f"d{i}"]
        g.add((d, RDF.type, S.Deployment))
        g.add((d, S.deployedSystem, n[f"cam{i}"]))
        g.add((d, S.deployedOnPlatform, n.mast1))
        g.add((d, link, station))
        g.add((station, RDF.type, S.Platform if model == "E1" else space(model, "schema").ObservingStation))
    g.add((n.mast1, RDF.type, S.Platform))
    g.add((n.other, OWL.differentFrom, n.station))
    return g


def query(g, model, case):
    # Candidate selection cannot use resource names or the expected answer.
    link = X.atStation if model == "E3" else S.deployedOnPlatform
    role = S.Platform if model == "E1" else space(model, "schema").ObservingStation
    return {
        row[0] for row in g.query(f"""
        SELECT DISTINCT ?station WHERE {{
          <{X}{model}/{case}/d0> <{link}> ?station .
          <{X}{model}/{case}/d1> <{link}> ?station .
          ?station a <{role}> .
        }}""")}


def evaluate(g, model, full):
    print(model, "station entails Platform:", (space(model, "camera").station, RDF.type, S.Platform) in g)
    extras = 0
    for case, rows in CASES.items():
        n = space(model, case)
        label = f"{model} {case}"
        check(((n.station, RDF.type, S.Platform) in g) == (model != "E3"), label)
        candidates = query(g, model, case)
        expected = {n.station}
        if model == "E1" and rows[0][1] == rows[1][1]:
            expected.add(n[rows[0][1]])
        check(candidates == expected, f"{label}: {candidates}")
        for i, (camera, mount, site, start, end) in enumerate(rows):
            d, period = n[f"d{i}"], n[f"period{i}"]
            platforms = {n[mount]} if model == "E3" else {n[mount], n.station}
            systems = set(g.objects(d, S.deployedSystem))
            extra = systems - {n[camera]}
            check(n[camera] in systems, label)
            # Regression oracle for THIS snapshot, not desired domain behaviour.
            check(extra == (platforms if full else set()), f"{label} unexpected delta: {extra}")
            extras += len(extra)
            for predicate, values in [(S.deployedOnPlatform, platforms),
                                      (P.atLocation, {n[site]}), (T.hasTime, {period})]:
                check(set(g.objects(d, predicate)) == values, f"{label} {predicate} {set(g.objects(d,predicate))}")
            check((period, RDF.type, T.Interval) in g, label)
            check((n[mount], S.inDeployment, d) in g, label)
            check((n[camera], S.systemDeployment, d) in g, label)
            for prop, year in [(T.hasBeginning, start), (T.hasEnd, end)]:
                dates = {v.toPython() for t in g.objects(period, prop) for v in g.objects(t, T.inXSDDate)}
                check(dates == {date(year, 1, 1)}, label)
        print(f"  {case:10} common station candidates={len(candidates)}",
              "UNIQUE" if len(candidates) == 1 else "AMBIGUOUS")
    n = space(model, "control")
    hits = query(g, model, "control")
    check(hits == ({n.mast1} if model == "E1" else set()), str(hits))
    print("  Distinct stations on one mount: false candidates =", len(hits))
    print("  Additional deployedSystem links (12 deployments):", extras)
    if extras:
        print("  WARNING: platform links also entail deployedSystem in this profile.")


def main():
    models = ("E1", "E2", "E3")
    for full in (True, False):
        print("Profile:", "FULL" if full else "WITHOUT deprecated modules (diagnostic subset)", flush=True)
        g = references(full)
        # Disjoint fixture IRIs and model-specific class IRIs prevent E2
        # subclass axioms leaking to E3. No cross-model identity links.
        for model in models:
            g += fixture(model)
        expand(g)
        print("Diagnostics=0, unexpected local sameAs=0")
        for model in models:
            evaluate(g, model, full)
    print("T13.2e regression PASS (includes reproduced warnings).")
    print("Continuity is supplied by the fixture. UNIQUE does not prove identity.")


if __name__ == "__main__":
    main()
