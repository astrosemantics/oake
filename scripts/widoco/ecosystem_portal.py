"""Compact static dashboard navigation; no live collection or private metrics."""
import html
import json
from pathlib import Path

BASE = 'https://astrosemantics.github.io/oake/'
REPO = 'https://github.com/astrosemantics/oake'
ROOT = Path(__file__).resolve().parents[2]
DASHBOARDS = [('releases', 'Ontology & Releases'), ('fairness', 'FAIRness'),
              ('registries', 'External Registries'), ('graphs', 'Knowledge Graphs'),
              ('quality', 'Semantic Quality')]


def link(url, label):
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(label)}</a>'


def write_dashboards(output, version, doi, concept):
    output = Path(output)
    assets = output / 'assets'
    assets.mkdir(exist_ok=True)
    (assets / 'portal.css').write_bytes(Path(__file__).with_name('portal.css').read_bytes())
    folder = output / 'ecosystem'
    folder.mkdir(exist_ok=True)
    catalogues = json.loads((ROOT / 'config/catalogue-discovery.json').read_text(encoding='utf-8'))
    graphs = {'schema_version': 1, 'ontology_release': version, 'graphs': [
        {'id': 'stars1523', 'label': 'TESS-W stars1523', 'status': 'documentary development pilot', 'source': REPO+'/blob/main/examples/stars1523-real-pilot.ttl', 'live_monitoring': False, 'last_retrieval': None},
        {'id': 'stars4all', 'label': 'STARS4ALL', 'status': 'pending provider approval', 'source': REPO+'/issues/206', 'live_monitoring': False, 'last_retrieval': None}]}
    for filename, data in [('catalogues.json', catalogues), ('graphs.json', graphs)]:
        (folder / filename).write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')
    rows = {}
    for status, label in [('registered','Registered'), ('pending','Pending')]:
        rows[status] = ''.join(link(c['links'][0]['url'], c['name']) for c in catalogues['catalogues'] if c['status']==status)
    footer = '<div class="catalogue-row"><strong>Catalogues · Registered</strong>'+rows['registered']+'</div><div class="catalogue-row"><strong>Pending</strong>'+rows['pending']+'</div>'
    catalogue_details = ''.join('<li><strong>'+html.escape(c['name'])+'</strong> — '+c['status']+' · '+' · '.join(link(x['url'],x['label']) for x in c['links'])+'</li>' for c in catalogues['catalogues'])
    content = {
        'releases': f'<p>Published ontology version: {html.escape(version)}</p><p>{link("https://doi.org/"+doi,"Release DOI")} · {link("https://doi.org/"+concept,"Concept DOI")} · {link(REPO+"/releases/tag/v"+version,"Release")} · {link("../index.html","RDF distributions and documentation")}</p>',
        'fairness': '<p>'+link(REPO+'/blob/main/FAIRNESS.md','Existing FAIRness dashboard')+'</p><p>Live project monitoring may refer to a different release.</p>',
        'registries': '<p>Declared catalogue status; not a live verification. Pending requests are not confirmed registrations.</p><ul>'+catalogue_details+'</ul><p>'+link('catalogues.json','Machine-readable catalogue registry (JSON)')+'</p>',
        'graphs': '<p>Development resources may be newer than the published ontology. No live collection or publication of network data.</p><ul>'+''.join('<li>'+link(g['source'],g['label'])+' — '+g['status']+'</li>' for g in graphs['graphs'])+'</ul><p>'+link('graphs.json','Machine-readable graph registry (JSON)')+'</p>',
        'quality': '<p>Detailed dashboard planned. Existing evidence: '+link(REPO+'/actions','CI checks')+' · '+link(REPO+'/blob/main/docs/audits/v0.2.0-cq-coverage.md','Development CQ coverage')+'</p>'}
    parts = []
    for slug, title in DASHBOARDS:
        url = BASE+'ecosystem/'+slug+'.html'
        parts.append({'@type':'WebPage','name':title,'url':url})
        (folder/(slug+'.html')).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)} — OAKE</title><link rel="canonical" href="{url}"><link rel="stylesheet" href="../assets/portal.css"></head><body><main><header><p>{link("../index.html","OAKE home")}</p><h1>{html.escape(title)}</h1></header><section class="card dashboard-card">{content[slug]}</section></main></body></html>', encoding='utf-8')
    parts.extend({'@type':'DataDownload','name':name,'contentUrl':BASE+'ecosystem/'+filename,'encodingFormat':'application/json'} for name,filename in [('Catalogue registry','catalogues.json'),('Graph registry','graphs.json')])
    return ''.join('<li>'+link('ecosystem/'+slug+'.html',title)+'</li>' for slug,title in DASHBOARDS), footer, parts
