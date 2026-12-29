"""Record actual CI step outcomes, not inferred pass results."""
import datetime, hashlib, json, os, sys
from pathlib import Path
from rdflib import Graph, OWL, URIRef

def digest(path):
    p = Path(path)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None

if __name__ == '__main__':
    source = Path('ontology/oake.ttl')
    version = str(Graph().parse(source, format='turtle').value(URIRef('https://w3id.org/astrosemantics/oake/'), OWL.versionInfo))
    report = dict(schema_version=1, workflow=sys.argv[1], version=version,
                  commit=os.environ['GITHUB_SHA'], run_id=os.environ['GITHUB_RUN_ID'],
                  attempt=os.environ['GITHUB_RUN_ATTEMPT'],
                  observed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  source_sha256=digest(source), distribution_sha256=digest('dist/oake.ttl'),
                  core_sha256=digest('dist/oake-core.ttl'),
                  checks={k[6:].lower(): v or 'not_run' for k,v in os.environ.items() if k.startswith('CHECK_')})
    Path('quality-report.json').write_text(json.dumps(report, indent=2)+'\n')
