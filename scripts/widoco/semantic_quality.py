"""Build-time metrics, with explicit scope and no inferred validation results."""
import hashlib
import html
import json
import re
from rdflib import Graph, URIRef, Literal, RDF, OWL, RDFS, SKOS

BASE = 'https://w3id.org/astrosemantics/oake/'
LANGS = 'en fr es ar zh-hans ru de it pt ja hi'.split()
KINDS = {'Classes': OWL.Class, 'Object properties': OWL.ObjectProperty,
         'Datatype properties': OWL.DatatypeProperty, 'Annotation properties': OWL.AnnotationProperty}


def collect(path):
    graph = Graph().parse(path, format='turtle')
    owned = lambda s: isinstance(s, URIRef) and str(s).startswith(BASE) and str(s) != BASE
    groups = {k: {s for s in graph.subjects(RDF.type, v) if owned(s)} for k,v in KINDS.items()}
    terms = set().union(*groups.values())
    def covered(term, predicate, lang):
        return any(isinstance(v, Literal) and (v.language or '').lower() == lang and str(v).strip() for v in graph.objects(term, predicate))
    return {'version': str(graph.value(URIRef(BASE), OWL.versionInfo) or 'Unknown'),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'triples': len(graph), 'terms': len(terms), 'counts': {k:len(v) for k,v in groups.items()},
            'languages': {lang: {'labels':sum(covered(t,RDFS.label,lang) for t in terms),
                                 'definitions':sum(covered(t,SKOS.definition,lang) for t in terms)} for lang in LANGS}}


def audit(path):
    rows = re.findall(r'^\| CQ(\d+) \|[^\n|]*\| [TPN] \| ([TPN]) \|', path.read_text(encoding='utf-8'), re.M)
    if sorted(int(n) for n,_ in rows) != list(range(1,51)):
        raise ValueError('Unexpected CQ audit inventory')
    return {k:[int(n) for n,s in rows if s==k] for k in 'TPN'}


def render(root, output, folder, version, table, link):
    published = collect(output/'ontology.ttl') if (output/'ontology.ttl').is_file() else None
    if published and published['version'] != version:
        raise ValueError('Published ontology version mismatch')
    development = collect(root/'ontology/oake.ttl')
    cq = audit(root/'docs/audits/v0.2.0-cq-coverage.md')
    data = {'schema_version':1, 'published':published, 'development':development,
            'development_cq_checkpoint':{'source':'docs/audits/v0.2.0-cq-coverage.md','status':cq},
            'validation':{'owl_2_dl':None,'hermit':None,'shacl':None,'regression_tests':None}}
    (folder/'quality.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    esc = lambda v: html.escape(str(v))
    repo = 'https://github.com/astrosemantics/oake'
    def value(report,key): return esc(report[key]) if report else 'Not available'
    rows = [('RDF triples',value(published,'triples'),value(development,'triples')),('Distinct owned terms',value(published,'terms'),value(development,'terms'))]
    rows += [(k,esc(published['counts'][k]) if published else 'Not available',esc(development['counts'][k])) for k in KINDS]
    def fraction(report,lang,key): return f"{report['languages'][lang][key]} / {report['terms']}" if report else 'Not available'
    return ('<p>Build-time RDF metrics. Published release '+esc(version)+'; development source declares '+esc(development['version'])+'. Development evidence is not release acceptance.</p>'
        '<h2>Ontology at a glance</h2>'+table(['Metric','Published release','Development source'],rows)
        +'<h2>Logical quality</h2><p>OWL 2 DL, HermiT and unsatisfiable classes: no version-bound result collected. '+link(repo+'/actions/workflows/owl-validation.yml','OWL validation runs')+'</p>'
        +'<h2>Competency questions</h2><p>Development checkpoint only; selected scenarios, not full acceptance.</p><div class="quality-cards">'+''.join(f'<div><strong>{len(cq[k])} / 50</strong><br>{label}</div>' for k,label in [('T','Demonstrated'),('P','Partial'),('N','Not demonstrated')])+'</div><p>Partial: '+esc(', '.join('CQ'+str(n) for n in cq['P']) or 'None')+' · '+link(repo+'/blob/main/docs/audits/v0.2.0-cq-coverage.md','Audit and limitations')+'</p>'
        +'<h2>Multilingual coverage</h2>'+table(['Language','Release labels','Release definitions','Development labels','Development definitions'],[(lang,fraction(published,lang,'labels'),fraction(published,lang,'definitions'),fraction(development,lang,'labels'),fraction(development,lang,'definitions')) for lang in LANGS])
        +'<h2>Automated validation</h2><p>SHACL and regression test outcomes not collected; no pass claim. '+link(repo+'/actions/workflows/quality-checks.yml','CI checks')+'</p>'
        +'<h2>Quality evolution</h2><p>Historical version-bound results not yet collected. No trend inferred from this snapshot.</p><p>'+link('quality.json','Machine-readable quality snapshot (JSON)')+'</p>')
