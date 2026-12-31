"""T13.2f. Reproduce one inference without OAKE, network access or file writes."""
import argparse
from hashlib import sha256
from importlib.metadata import version
from itertools import combinations
from pathlib import Path

from owlrl import OWLRL_Semantics
from rdflib import Graph, Namespace, OWL, RDFS

ROOT = Path(__file__).resolve().parent
REF = ROOT / "reference-ontologies" / "sosa-ssn-2023"
PIN = "4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43"
S = Namespace("http://www.w3.org/ns/sosa/")
N = Namespace("http://www.w3.org/ns/ssn/")
X = Namespace("https://example.org/oake/audit167/t132f/")
D, M = X.deployment, X.mast
SEED = (D, S.deployedOnPlatform, M)
AXIOMS = (
    (S.deployedOnPlatform, RDFS.subPropertyOf, S.deployedAsset),
    (S.deployedAsset, OWL.inverseOf, S.hasDeployment),
    (N.hasDeployment, OWL.equivalentProperty, S.hasDeployment),
    (N.hasDeployment, OWL.inverseOf, N.deployedSystem),
    (N.deployedSystem, OWL.equivalentProperty, S.deployedSystem),
)
STEPS = (
    (D, S.deployedAsset, M),
    (M, S.hasDeployment, D),
    (M, N.hasDeployment, D),
    (D, N.deployedSystem, M),
    (D, S.deployedSystem, M),
)
TARGET = STEPS[-1]


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def probe(triples, expected, label):
    graph = Graph()
    for triple in triples:
        graph.add(triple)
    require(TARGET not in graph, f"{label}: target already asserted")
    engine = OWLRL_Semantics(graph, False, False, False)
    engine.closure()
    require(not engine.error_messages, f"{label}: {engine.error_messages}")
    require((TARGET in graph) == expected, f"{label}: expected entailment={expected}")
    require((D, OWL.sameAs, M) not in graph and (M, OWL.sameAs, D) not in graph,
            f"{label}: unexpected identity")
    return graph


def minimal():
    fixture = Graph().parse(ROOT / "deployment-entailment-minimal.ttl", format="turtle")
    require(set(fixture) == {SEED, *AXIOMS}, "Unexpected fixture content")
    graph = probe(fixture, True, "minimal")
    require(all(t in graph for t in STEPS), "Incomplete witness")
    print("Minimal: target absent before closure, present after closure. Witness: 5/5.")
    count = 0
    for size in range(len(fixture)):
        for subset in combinations(fixture, size):
            probe(subset, False, f"subset {count}")
            count += 1
    print(f"Proper subsets without target: {count}/63")


def corpus():
    files = sorted(REF.glob("*.ttl"))
    digest = sha256("".join(sha256(f.read_bytes()).hexdigest() for f in files).encode())
    require(len(files) == 12 and digest.hexdigest() == PIN, f"Check snapshot in {REF}")
    modules = {f.stem: Graph().parse(f, format="turtle") for f in files}
    for i, axiom in enumerate(AXIOMS):
        name = "sosa-common" if i < 2 else "ssn-deprecated"
        require(axiom in modules[name], f"Missing axiom {i+1} in {name}")
    print("Snapshot verified. Source axioms: 5/5.")
    common = {"sosa-common"}
    all_names = set(modules)
    profiles = [
        ("common alone", common, False),
        ("common + sosa-deprecated", common | {"sosa-deprecated"}, False),
        ("common + ssn-deprecated", common | {"ssn-deprecated"}, True),
        ("all except ssn-deprecated", all_names - {"ssn-deprecated"}, False),
        ("all 12 modules", all_names, True),
    ]
    for label, names, expected in profiles:
        # Only the seed is added to the selected modules, never the five axioms.
        # This is an explicit graph union. No owl:imports are followed.
        g = Graph()
        for name in sorted(names):
            g += modules[name]
        g.add(SEED)
        probe(g, expected, label)
        print(f"{label}: deployedSystem inferred = {expected}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", action="store_true", help="also check the pinned local modules")
    args = parser.parse_args()
    print("RDFLib", version("rdflib"), "owlrl", version("owlrl"))
    minimal()
    if args.corpus:
        corpus()
    print("T13.2f PASS: observed behaviour reproduced. Intent remains open.")
