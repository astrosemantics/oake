"""Collect explicit RDF declarations; never infer OWL property types from usage."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from rdflib import Graph, URIRef, RDF, RDFS, OWL, Literal

ROOT = Path(__file__).resolve().parents[1]
# Candidate publisher endpoints; successful retrieval is not proof of authority.
SOURCES = {
 'http://creativecommons.org/ns#': 'https://creativecommons.org/ns',
 'http://kannel.open.ac.uk/ontology#': 'http://kannel.open.ac.uk/ontology',
 'http://omv.ontoware.org/2005/05/ontology#': 'http://omv.ontoware.org/2005/05/ontology',
 'http://purl.org/dc/terms/': 'https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_terms.rdf',
 'http://purl.org/pav/': 'http://purl.org/pav/',
 'http://purl.org/spar/datacite/': 'http://purl.org/spar/datacite',
 'http://purl.org/vocommons/voaf#': 'http://purl.org/vocommons/voaf',
 'http://www.essepuntato.it/2010/06/literalreification/': 'http://www.essepuntato.it/2010/06/literalreification',
 'http://www.w3.org/ns/adms#': 'https://www.w3.org/ns/adms',
 'http://www.w3.org/ns/dcat#': 'https://www.w3.org/ns/dcat3.ttl',
 'http://www.w3.org/ns/prov#': 'https://www.w3.org/ns/prov-o-20130430',
 'http://xmlns.com/foaf/0.1/': 'http://xmlns.com/foaf/spec/index.rdf',
 'https://schema.org/': 'https://schema.org/version/latest/schemaorg-current-https.ttl',
 'https://w3id.org/mod#': 'https://w3id.org/mod',
}

def fetch(url):
    with urlopen(Request(url, headers={'Accept':'text/turtle, application/rdf+xml, application/ld+json', 'User-Agent':'OAKE-property-audit/1.0'}), timeout=15) as response:
        data = response.read(20_000_001)
        final = response.geturl()
        mime = response.headers.get_content_type()
    if len(data)>20_000_000: raise ValueError('Response too large')
    fmt = {'text/turtle':'turtle','application/rdf+xml':'xml','application/ld+json':'json-ld','application/n-triples':'nt'}.get(mime)
    if not fmt: raise ValueError('Unsupported MIME: '+mime)
    graph = Graph().parse(data=data, format=fmt, publicID=final)
    return graph, {'requested':url,'resolved':final,'mime':mime,'sha256':hashlib.sha256(data).hexdigest(),'triples':len(graph)}

def inspect(graph, term):
    return {name:sorted(map(str,graph.objects(term,p))) for name,p in [('types',RDF.type),('domains',RDFS.domain),('ranges',RDFS.range),('deprecated',OWL.deprecated),('domainIncludes',URIRef('https://schema.org/domainIncludes')),('rangeIncludes',URIRef('https://schema.org/rangeIncludes'))]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    local=Graph().parse(ROOT/'ontology/oake.ttl',format='turtle')
    terms=[URIRef(x.strip()) for x in (ROOT/'docs/fairness/external-properties.txt').read_text(encoding='utf-8-sig').splitlines() if x.strip()]
    terms.append(URIRef('http://purl.org/spar/datacite/ResourceIdentifier'))
    sources={}; rows=[]
    for ns,url in SOURCES.items():
        print('Retrieving',url,flush=True)
        try: graph, evidence=fetch(url)
        except Exception as exc: graph=Graph(); evidence={'requested':url,'error':str(exc)}
        sources[ns]=evidence
        for term in (t for t in terms if str(t).startswith(ns)):
            pairs=list(local.subject_objects(term)); info=inspect(graph,term)
            rows.append({'iri':str(term),'source_namespace':ns,'status':'retrieval_failed' if 'error' in evidence else 'explicit_type_found' if info['types'] else 'no_explicit_type_found',**info,'local_predicate_uses':len(pairs),'local_literal_objects':sum(isinstance(o,Literal) for s,o in pairs),'local_resource_objects':sum(not isinstance(o,Literal) for s,o in pairs),'local_type_uses':len(list(local.subjects(RDF.type,term)))})
    assert len(rows)==len(terms)==74
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps({'observed_at':datetime.now(timezone.utc).isoformat(),'sources':sources,'terms':rows},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Wrote',args.output,';',sum(r['status']=='explicit_type_found' for r in rows),'explicit types out of',len(rows))
if __name__=='__main__': main()
