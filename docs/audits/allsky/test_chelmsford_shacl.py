"""T14.6d: validate explicit and inferred documentary data separately."""
from pathlib import Path
from hashlib import sha256
from rdflib import Graph, Namespace, RDF
from pyshacl import validate
from owlrl import OWLRL_Semantics
import pyshacl
import runpy

ROOT = Path(__file__).resolve().parent
EX = Namespace('https://example.org/oake/audit167/chelmsford/')
SH = Namespace('http://www.w3.org/ns/shacl#')
PROFILES = ('documentary-provenance-shapes', 'allsky-profile-shapes', 'chelmsford-skies-shapes')
PARTS = ('identity', 'history', 'environment', 'software', 'nightly', 'provenance')

def main():
    print('pySHACL:', pyshacl.__version__)
    data = Graph()
    for part in PARTS:
        data.parse(ROOT / f'chelmsford-skies-{part}.ttl', format='turtle')
    assert len(data) == 565, len(data)
    profiles = {name: Graph().parse(ROOT / f'{name}.ttl', format='turtle') for name in PROFILES}
    # Reuse the existing privacy shape unchanged, not its unrelated deployment/site targets.
    existing = Graph().parse(ROOT.parents[2] / 'shapes/allsky-documentary.ttl', format='turtle')
    node = Namespace('https://w3id.org/astrosemantics/oake/examples/allsky/').NoPreciseLocationShape
    privacy = Graph()
    for triple in existing.triples((node, None, None)):
        privacy.add(triple)
        if triple[1] == SH.property:
            for detail in existing.triples((triple[2], None, None)):
                privacy.add(detail)
    assert len(privacy) > 0
    profiles['existing-privacy'] = privacy
    def check(graph, phase):
        for name, shapes in profiles.items():
            conforms, report, message = validate(graph, shacl_graph=shapes, inference='none', meta_shacl=True)
            assert conforms, f'{phase}/{name}: {message}'
            print(f'{phase}/{name}: PASS')
    check(data, 'explicit')
    # Same pinned corpus as T14.4; no automatic downloads.
    ref = ROOT / 'reference-ontologies'
    mods = sorted((ref / 'sosa-ssn-2023').glob('*.ttl'))
    first = runpy.run_path(str(ROOT / 'test_chelmsford_identity.py'))
    env = runpy.run_path(str(ROOT / 'test_chelmsford_environment.py'))
    software = runpy.run_path(str(ROOT / 'test_chelmsford_software.py'))
    pin = sha256(''.join(sha256(f.read_bytes()).hexdigest() for f in mods).encode()).hexdigest()
    assert len(mods) == 12 and pin == first['PIN'], 'SOSA/SSN snapshot mismatch'
    for name, digest in [('saref.ttl', env['PIN']), ('prov-o.ttl', software['PROV_PIN'])]:
        path = ref / name
        assert sha256(path.read_bytes()).hexdigest() == digest, name
        data.parse(path, format='turtle')
    for path in mods + [ROOT.parents[2] / 'ontology/oake.ttl']:
        data.parse(path, format='turtle')
    engine = OWLRL_Semantics(data, False, False, False)
    engine.closure()
    assert not engine.error_messages, engine.error_messages
    check(data, 'OWL-RL')
    print('T14.6d PASS. Documentary profiles only; no completeness or privacy guarantee.')

if __name__ == '__main__':
    main()
