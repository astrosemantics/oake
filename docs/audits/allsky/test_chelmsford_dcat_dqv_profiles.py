"""T14.7e.2: differential OWL-RL on pinned local schemas and nine data graphs."""
import argparse
import hashlib
import json
from pathlib import Path
import rdflib
from rdflib import Graph, URIRef, RDF, OWL

ROOT = Path(__file__).resolve().parent
REF = ROOT / 'reference-ontologies'
X = 'https://example.org/oake/audit167/chelmsford/'
PARTS = ('identity', 'history', 'environment', 'software', 'nightly', 'provenance',
         'networks', 'infrastructure-control', 'services-quality')
STAGES = ((), ('dcat.ttl', 'skos.rdf'), ('dqv.ttl',), ('data-cube.ttl',), ('rdfs.ttl',))

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def pinned(folder, entries):
    result = {}
    for e in entries:
        path = folder / e['filename']
        raw = path.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == e['sha256'].lower(), f'Hash mismatch: {path}')
        g = Graph().parse(data=raw, format=e.get('format', 'turtle'), publicID=e['source_url'])
        require(len(g) == e['triple_count'], f'Triple count mismatch: {path}')
        result[path.name] = g
    return result

def manifest(folder):
    return json.loads((folder / 'manifest.json').read_text(encoding='utf-8-sig'))

def local(n):
    return isinstance(n, URIRef) and str(n).startswith(X)

def projection(g):
    return {(s,p,o) for s,p,o in g if (local(s) or local(o)) and isinstance(s, URIRef)
            and isinstance(o, URIRef) and not (p == OWL.sameAs and s == o)}

def encode(triples):
    return sorted([str(s),str(p),str(o)] for s,p,o in triples)

def prepare():
    base = Graph()
    parent = manifest(REF)['ontologies']
    names = {'prov-o.ttl','saref.ttl','dcterms.ttl','owl-time.ttl'}
    for g in pinned(REF, [e for e in parent if e['filename'] in names]).values():
        base += g
    folder = REF / 'sosa-ssn-2023'
    modules = pinned(folder, manifest(folder)['files'])
    require(len(modules)==12, 'Expected twelve SOSA/SSN modules')
    for g in modules.values(): base += g
    core = ROOT.parents[2] / 'ontology' / 'oake.ttl'
    require(hashlib.sha256(core.read_bytes()).hexdigest() == '9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd', 'OAKE core mismatch')
    base.parse(core, format='turtle')
    folder = REF / 'dcat-dqv'
    extra = pinned(folder, manifest(folder)['files'])
    require(set(extra)==set(sum(STAGES, ())), 'Unexpected extension files')
    data = Graph()
    for part in PARTS: data.parse(ROOT / f'chelmsford-skies-{part}.ttl', format='turtle')
    return base, extra, data

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', type=Path)
    ap.add_argument('--explicit-only', action='store_true')
    args = ap.parse_args()
    base, extra, data = prepare()
    print(f'Pinned schemas verified; base={len(base)}, data={len(data)}')
    if args.explicit_only: return
    from owlrl import OWLRL_Semantics, __version__ as owlrl_version
    def close(g):
        engine = OWLRL_Semantics(g, False, False, False)
        engine.closure()
        return list(engine.error_messages)
    report = {'rdflib':rdflib.__version__, 'owlrl':owlrl_version, 'data_triples':len(data), 'profiles':[]}
    previous = set()
    for i, stage in enumerate(STAGES):
        for name in stage: base += extra[name]
        ref = base + Graph(); combined = base + data
        before = len(combined)
        ref_errors = close(ref); errors = close(combined)
        inferred = projection(combined) - projection(ref) - projection(data)
        added = inferred - previous; lost = previous - inferred
        identities = {t for t in projection(combined) if t[1]==OWL.sameAs and t[0]!=t[2]}
        row = dict(profile=f'P{i}', reference_explicit=len(base), reference_closure=len(ref), combined_explicit=before,
                   combined_closure=len(combined), inferred_named_local=len(inferred), inferred_types=sum(p==RDF.type for s,p,o in inferred),
                   inferred_relations=sum(p!=RDF.type for s,p,o in inferred), added=encode(added), lost=encode(lost),
                   nonreflexive_local_sameas=encode(identities), reference_diagnostics=ref_errors, diagnostics=errors)
        report['profiles'].append(row)
        print(f'P{i}: ref {len(base)} -> {len(ref)}; combined {before} -> {len(combined)}; local inferred {len(inferred)} (types {row["inferred_types"]}, relations {row["inferred_relations"]}); +{len(added)}/-{len(lost)}; sameAs {len(identities)}; diagnostics {len(ref_errors)}/{len(errors)}')
        previous = inferred
    if args.json: args.json.write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
    require(all(not r['diagnostics'] and not r['reference_diagnostics'] and not r['nonreflexive_local_sameas'] for r in report['profiles']), 'Review diagnostics or identities')
    print('T14.7e.2 PASS (bounded OWL-RL diagnostics and identity checks)')

if __name__ == '__main__': main()
