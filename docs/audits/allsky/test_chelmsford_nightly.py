"""T14.5. Offline audit. Data files and previous tests must be adjacent."""
import csv
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from rdflib import Graph, Namespace, Literal, RDF, OWL
from rdflib.compare import isomorphic
from owlrl import OWLRL_Semantics

ROOT = Path(__file__).resolve().parent
mapper = run_path(str(ROOT / "chelmsford_nightly.py"))
prior = run_path(str(ROOT / "test_chelmsford_software.py"))
X, N, P = (mapper[k] for k in ("X", "N", "P"))
S = Namespace("http://www.w3.org/ns/sosa/")
check = prior["check"]


def evidence(doc):
    night = doc["night"]
    cov = night["coverage"]
    products = doc["products"]
    values = [doc["schema_version"], doc["revision"], doc["generated_utc"], night["camera"],
              cov["first_recorded_utc"], cov["last_recorded_utc"], night["closed_utc"],
              str(night["summary"]["late_rows"]).lower()]
    keys = sorted(products)
    values.extend(products[k]["status"] for k in keys)
    values.extend([products["panorama_timelapse"]["media"]["video"]["fps"],
                   products["panorama_still"]["media"]["image"]["derived_from"]])
    with (ROOT / "chelmsford-skies-inventory.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["source_code"] == "J1"]
    check(len(rows) == len(values) == 17, "J1 entry count")
    for i, (row, value) in enumerate(zip(rows, values), 76):
        check(row["id"] == f"CS-{i:03}" and row["value"] == str(value)
              and row["source_locator"] == mapper["URL"], row["id"])
        if 84 <= i <= 90:
            check(row["entity_label"] == "products." + keys[i-84], "Product identifier")


def verify(g):
    def exact(s, p, obj):
        check(set(g.objects(s, p)) == {obj}, str(p))
    exact(N.report, P.wasDerivedFrom, N.response)
    exact(N.response, X.revision, Literal(179))
    exact(N.response, X.baseRevision, Literal(178))
    exact(N.report, X.summaryRevision, Literal(2))
    exact(N.report, X.closedUTC, mapper["utc"]("2026-12-29T08:29:25Z"))
    exact(N.report, X.lastRecordedUTC, mapper["utc"]("2026-12-30T07:24:23Z"))
    slots = set(g.objects(N.report, X.productEntry))
    check(len(slots) == 7, "Expected seven status records")
    absent = N.star_trail_timelapse
    check(absent in slots and not any(g.objects(absent, X.product)), "Invented absent product")
    exact(absent, X.status, Literal("not_produced"))
    exact(absent, X.reason, Literal("not_in_scope"))
    for slot in slots - {absent}:
        exact(slot, X.status, Literal("available"))
        product = g.value(slot, X.product, any=False)
        check(product is not None, "Missing product")
        exact(product, X.revision, Literal(1))
    media = set(g.objects(None, X.mediaEntry))
    check(len(media) == 8 and len({g.value(m, X.reportedSha256) for m in media}) == 6,
          "Media roles or digests collapsed")
    matches = set(tuple(row) for row in g.query(f"""
      PREFIX ex: <{X}>
      SELECT DISTINCT ?child ?video WHERE {{
        ?child ex:reportedSourceDigest ?digest .
        ?video ex:reportedSha256 ?digest ; ex:mediaRole "video" .
      }}"""))
    expected = set()
    for prefix in ("", "panorama_"):
        stem = prefix + "timelapse/r1/"
        video = N[stem + "video"]
        exact(video, X.playbackFPS, Literal(25))
        still = "panorama_still" if prefix else "timelapse_still"
        expected.update([(N[still + "/r1/image"], video), (N[stem + "poster"], video)])
    check(matches == expected, "Source digest mismatch")
    for s, p, o in g:
        if not str(s).startswith(str(N)):
            continue
        check(not (p == RDF.type and o in (S.Observation, P.Activity)), "Invented event")
        check(p not in (S.resultTime, S.phenomenonTime, S.hasSimpleResult, S.hasResult),
              "Invented observation fact")
        check(not (p == OWL.sameAs and s != o), "Merged roles")
        check(not (s in media and p == P.wasDerivedFrom), "Unverified media lineage")


def main():
    doc = mapper["load"]()
    evidence(doc)
    g = Graph().parse(ROOT / "chelmsford-skies-nightly.ttl", format="turtle")
    check(isomorphic(g, mapper["convert"](doc)), "Stored RDF differs from conversion")
    verify(g)
    print(f"J1 SHA-256 + inventory 17/17 + RDF round-trip PASS ({len(g)} triples)")
    print("6 available, 1 not produced. 8 media roles, 6 reported hashes, 4 source matches.")
    for path, value in [
        ("revision", 180), ("products.keogram.media.image.sha256", "bad"),
        ("products.star_trail_timelapse.status", "unavailable"),
        ("products.star_trail_timelapse.revision", 1),
        ("night.closed_utc", "2026-12-29T08:29:25"),
        ("products.timelapse.media", None),
    ]:
        clone = deepcopy(doc)
        fields = path.split(".")
        target = clone
        for key in fields[:-1]:
            target = target[key]
        target[fields[-1]] = value
        try:
            mapper["convert"](clone)
        except ValueError:
            continue
        raise AssertionError(path)
    for t in [(N.fake, RDF.type, S.Observation), (N.fake, RDF.type, P.Activity),
              (N.star_trail_timelapse, X.product, N.fake),
              (N["panorama_still/r1/image"], P.wasDerivedFrom, N.fake)]:
        trial = g + Graph()
        trial.add(t)
        try:
            verify(trial)
        except AssertionError:
            continue
        raise AssertionError(t)
    print("Negative controls: 10/10")
    for part in ("identity", "history", "environment", "software"):
        g.parse(ROOT / f"chelmsford-skies-{part}.ttl", format="turtle")
    ref = prior["REF"]
    files = sorted((ref / "sosa-ssn-2023").glob("*.ttl"))
    pin = sha256("".join(sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()
    check(len(files) == 12 and pin == prior["first"]["PIN"], "SOSA/SSN snapshot")
    for name, digest in [("prov-o.ttl", prior["PROV_PIN"]), ("saref.ttl", prior["env"]["PIN"])]:
        check(sha256((ref / name).read_bytes()).hexdigest() == digest, name)
        files.append(ref / name)
    for f in files + [ROOT.parents[2] / "ontology" / "oake.ttl"]:
        g.parse(f, format="turtle")
    engine = OWLRL_Semantics(g, False, False, False)
    engine.closure()
    check(not engine.error_messages, str(engine.error_messages))
    for module in (prior["history"], prior["env"], prior):
        module["validate"](g)
    verify(g)
    print("T14.5 PASS. OWL-RL diagnostics=0. No individual exposures or media bytes verified.")


if __name__ == "__main__":
    main()
