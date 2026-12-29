"""Build-time metrics, with explicit scope and no inferred validation results."""
import os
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


def select_evidence(reports, commit, digest, field):
    if not commit or not digest:
        return {}
    selected = {}
    for report in sorted(reports, key=lambda r:r['observed_at']):
        if report['commit'] == commit and report.get(field) == digest:
            selected[report['workflow']] = report
    return selected


def render(root, output, folder, version, table, link):
    published = collect(output/'ontology.ttl') if (output/'ontology.ttl').is_file() else None
    if published and published['version'] != version:
        raise ValueError('Published ontology version mismatch')
    development = collect(root/'ontology/oake.ttl')
    cq = audit(root/'docs/audits/v0.2.0-cq-coverage.md')
    data = {'schema_version':1, 'published':published, 'development':development,
            'development_cq_checkpoint':{'source':'docs/audits/v0.2.0-cq-coverage.md','status':cq},
            'validation':{'owl_2_dl':None,'hermit':None,'shacl':None,'regression_tests':None}}
    evidence_path = root/'quality-evidence.json'
    reports = json.loads(evidence_path.read_text()) if evidence_path.is_file() else []
    release_checks = select_evidence(reports, os.getenv('OAKE_RELEASE_SHA'), published['sha256'] if published else None, 'distribution_sha256')
    dev_checks = select_evidence(reports, os.getenv('GITHUB_SHA'), development['sha256'], 'source_sha256')
    data['evidence'] = {'published':release_checks,'development':dev_checks}
    for report in dev_checks.values():
        for key in data['validation']:
            if key in report['checks']:
                data['validation'][key] = report['checks'][key]
    (folder/'quality-history.json').write_text(json.dumps(reports,indent=2)+'\n',encoding='utf-8')
    (folder/'quality.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    esc = lambda v: html.escape(str(v))
    repo = 'https://github.com/astrosemantics/oake'
    def value(report,key): return esc(report[key]) if report else 'Not available'
    rows = [('RDF triples',value(published,'triples'),value(development,'triples')),('Distinct owned terms',value(published,'terms'),value(development,'terms'))]
    rows += [(k,esc(published['counts'][k]) if published else 'Not available',esc(development['counts'][k])) for k in KINDS]
    def fraction(report,lang,key): return f"{report['languages'][lang][key]} / {report['terms']}" if report else 'Not available'
    def check_rows(keys):
        def cell(evidence,key):
            for report in evidence.values():
                if key in report['checks']:
                    status = report['checks'][key]
                    style = {'success':'registered','failure':'failure','cancelled':'pending','skipped':'planned','not_run':'planned'}.get(status,'planned')
                    return (f'<span class="status-badge status-{style}">{esc(status)}</span> · '+link(repo+'/actions/runs/'+str(int(report['run_id'])), 'CI run')
                            +'<br><small>'+esc(report['observed_at'])+' · '+link(repo+'/commit/'+esc(report['commit']),esc(report['commit'][:7]))+'</small>')
            return '<span class="status-badge status-planned">Not available</span>'
        return table(['Check','Published release','Development commit'],[(label,cell(release_checks,key),cell(dev_checks,key)) for key,label in keys])
    return ('<p>Build-time RDF metrics. Published release '+esc(version)+'; development source declares '+esc(development['version'])+'. Development evidence is not release acceptance.</p>'
        '<h2>Ontology at a glance</h2>'+table(['Metric','Published release','Development source'],rows)
        +'<h2>Logical quality</h2><p>Scope: generated logical core, not all external ontologies.</p>'+check_rows([('owl_2_dl','OWL 2 DL'),('hermit','HermiT reasoning'),('named_classes','Named class check')])
        +'<h2>Competency questions</h2><p>Development checkpoint only; selected scenarios, not full acceptance.</p><div class="quality-cards">'+''.join(f'<div><strong>{len(cq[k])} / 50</strong><br>{label}</div>' for k,label in [('T','Demonstrated'),('P','Partial'),('N','Not demonstrated')])+'</div><p>Partial: '+esc(', '.join('CQ'+str(n) for n in cq['P']) or 'None')+' · '+link(repo+'/blob/main/docs/audits/v0.2.0-cq-coverage.md','Audit and limitations')+'</p>'
        +'<h2>Multilingual coverage</h2>'+table(['Language','Release labels','Release definitions','Development labels','Development definitions'],[(lang,fraction(published,lang,'labels'),fraction(published,lang,'definitions'),fraction(development,lang,'labels'),fraction(development,lang,'definitions')) for lang in LANGS])
        +'<h2>Automated validation</h2>'+check_rows([('regression_tests','Unit and SHACL tests'),('shacl','Metadata SHACL'),('citation','Citation metadata'),('distributions','RDF build')])
        +'<h2>Quality evolution</h2><p>Archived CI reports and recently retained main-branch evidence. Historical coverage starts with available reports; no inferred results.</p><p>'+link('quality-history.json','Archived CI evidence (JSON)')+' · '+link('quality.json','Machine-readable quality snapshot (JSON)')+'</p>')
