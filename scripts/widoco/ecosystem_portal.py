"""Compact static dashboard navigation; no live collection or private metrics."""
import html
import json
import shutil
import mistune
from portal_icons import icon
from semantic_quality import render
from pathlib import Path

BASE = 'https://astrosemantics.github.io/oake/'
REPO = 'https://github.com/astrosemantics/oake'
ROOT = Path(__file__).resolve().parents[2]
DASHBOARDS = [('releases', 'Ontology & Releases'), ('fairness', 'FAIRness'),
              ('registries', 'External Registries'), ('graphs', 'Knowledge Graphs'),
              ('quality', 'Semantic Quality')]


def link(url, label, new_tab=False):
    attrs = ' target="_blank" rel="noopener noreferrer"' if new_tab else ""
    return f'<a href="{html.escape(url, quote=True)}"{attrs}>{html.escape(label)}</a>'


def write_dashboards(output, version, doi, concept):
    output = Path(output)
    assets = output / 'assets'
    assets.mkdir(exist_ok=True)
    (assets / 'portal.css').write_bytes(Path(__file__).with_name('portal.css').read_bytes())
    manifest = json.loads((ROOT / 'assets/logos/manifest.json').read_text(encoding='utf-8'))
    def visual(key):
        item = manifest.get(key)
        if item is None:
            return ''
        if not item['publication_approved']:
            return ''
        target = assets / 'logos' / item['file']
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / 'assets/logos' / item['file'], target)
        return f'<img class="registry-logo" src="../assets/logos/{html.escape(item["file"])}" alt="">'
    def badge(status):
        kind = {'registered': 'registered', 'pending': 'pending', 'indexed': 'registered',
                'pending provider approval': 'pending', 'Planned': 'planned'}.get(status, 'pilot')
        return f'<span class="status-badge status-{kind}">{html.escape(status)}</span>'
    def table(headers, rows):
        return '<div class="table-scroll"><table><thead><tr>' + ''.join('<th scope="col">'+h+'</th>' for h in headers) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+cell+'</td>' for cell in row)+'</tr>' for row in rows) + '</tbody></table></div>'
    # Render the generated Markdown at build time, with local chart copies.
    chart_dir = assets / 'fairness'
    chart_dir.mkdir(exist_ok=True)
    for chart in (ROOT / 'docs/assets/fairness').glob('*.svg'):
        shutil.copyfile(chart, chart_dir / chart.name)
    markdown = (ROOT / 'FAIRNESS.md').read_text(encoding='utf-8')
    # Relative Markdown references point to repository resources, except local charts.
    import re
    def rewrite(match):
        dest = match.group(1)
        if dest.startswith('docs/assets/fairness/'):
            return '](../assets/fairness/' + dest.rsplit('/',1)[1] + ')'
        if not dest.startswith(('https://','http://','#')):
            return '](' + REPO + '/blob/main/' + dest + ')'
        return match.group(0)
    markdown = re.sub(r'<!--.*?-->', '', markdown, flags=re.DOTALL)
    markdown = re.sub(r'\]\(([^)]+)\)', rewrite, markdown)
    # Only the repository-generated details/summary markup is retained; other HTML escaped.
    markdown = markdown.replace('<details>', '').replace('</details>', '').replace('<summary>All archived assessments</summary>', '')
    fairness_html = mistune.create_markdown(escape=True, plugins=['table'])(markdown)
    folder = output / 'ecosystem'
    folder.mkdir(exist_ok=True)
    catalogues = json.loads((ROOT / 'config/catalogue-discovery.json').read_text(encoding='utf-8'))
    graphs = {'schema_version': 1, 'ontology_release': version, 'graphs': [
        {'id': 'stars1523', 'label': 'TESS-W stars1523', 'status': 'documentary development pilot', 'source': REPO+'/blob/main/examples/stars1523-real-pilot.ttl', 'live_monitoring': False, 'last_retrieval': None},
        {'id': 'stars4all', 'label': 'STARS4ALL', 'status': 'pending provider approval', 'source': REPO+'/issues/206', 'live_monitoring': False, 'last_retrieval': None},
        {'id':'allsky','label':'Allsky — Kersaint-Plabennec','status':'documentary development pilot','source':REPO+'/blob/main/knowledge-graphs/allsky/kersaint-plabennec.ttl','operator_report_date':'2026-12-29','reported_operational_status':'not operational','location_precision':'municipality','live_monitoring':False,'last_retrieval':None},
        {'id':'indi-allsky','label':'INDI-AllSky','status':'Planned','source':REPO+'/issues/205','live_monitoring':False,'last_retrieval':None}]}
    for filename, data in [('catalogues.json', catalogues), ('graphs.json', graphs)]:
        (folder / filename).write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')
    rows = {}
    for status, label in [('registered','Registered'), ('pending','Pending'), ('indexed','Indexed')]:
        rows[status] = ''.join(link(c['links'][0]['url'], c['name']) for c in catalogues['catalogues'] if c['status']==status)
    footer = '<div class="catalogue-row"><strong>Catalogues · Registered</strong>'+rows['registered']+'</div><div class="catalogue-row"><strong>Pending</strong>'+rows['pending']+'</div><div class="catalogue-row"><strong>Indexed</strong>'+rows['indexed']+'</div>'
    catalogue_details = ''.join('<li><strong>'+html.escape(c['name'])+'</strong> — '+c['status']+' · '+' · '.join(link(x['url'],x['label']) for x in c['links'])+'</li>' for c in catalogues['catalogues'])
    catalogue_table = table(['Catalogue','Status','Indexed version','Links'], [(visual(c.get('logo_key'))+html.escape(c['name']), badge(c['status']), html.escape(c['indexed_version'] or 'Not verified'), ' · '.join(link(x['url'],x['label'],True) for x in c['links'])) for c in catalogues['catalogues']])
    graph_table = table(['Knowledge graph','Status','Resource'], [(visual(k)+html.escape(g['label']),badge(g['status']),link(g['source'],'Details',True) + ('<br>Operator report: 29 Dec 2026; not operational (not live)' if g['id']=='allsky' else '')) for k,g in zip(['tess-w','stars4all','allsky','indi-allsky'],graphs['graphs'])])
    content = {
        'releases': f'<p>Published ontology version: {html.escape(version)}</p><p>{link("https://doi.org/"+doi,"Release DOI")} · {link("https://doi.org/"+concept,"Concept DOI")} · {link(REPO+"/releases/tag/v"+version,"Release")} · {link("../index.html","RDF distributions and documentation")}</p>',
        'fairness': '<p>Monitoring snapshot at site build; assessments may refer to different releases. '+link(REPO+'/blob/main/FAIRNESS.md','Current source',True)+'</p><div class="evaluator-logos">'+visual('foops')+visual('ofaire')+'</div><div class="fairness-content">'+fairness_html+'</div>',
        'registries': '<p>Declared catalogue status; not a live verification. Pending requests are not confirmed registrations.</p>'+catalogue_table+'<p>'+link('catalogues.json','Machine-readable catalogue registry (JSON)')+'</p>',
        'graphs': '<p>Development resources may be newer than the published ontology. No live collection or publication of network data.</p>'+graph_table+'<p>'+link('graphs.json','Machine-readable graph registry (JSON)')+'</p>',
        'quality': render(ROOT, output, folder, version, table, link)}
    shutil.copyfile(ROOT / 'assets/logos/README.md', assets / 'logos-attribution.md')
    shutil.copyfile(ROOT / 'assets/logos/manifest.json', assets / 'logos-manifest.json')
    for slug in ('fairness', 'registries', 'graphs'):
        content[slug] += '<p class="visual-credits">' + link('../assets/logos-attribution.md', 'Visual credits and rights') + ' · ' + link('../assets/logos-manifest.json', 'Visual metadata (JSON)') + '</p>'
    parts = []
    for slug, title in DASHBOARDS:
        url = BASE+'ecosystem/'+slug+'.html'
        parts.append({'@type':'WebPage','name':title,'url':url})
        (folder/(slug+'.html')).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)} — OAKE</title><link rel="canonical" href="{url}"><link rel="stylesheet" href="../assets/portal.css"></head><body><main><header><p>{link("../index.html","OAKE home")}</p><h1>{html.escape(title)}</h1></header><section class="card dashboard-card">{content[slug]}</section></main></body></html>', encoding='utf-8')
    parts.extend({'@type':'DataDownload','name':name,'contentUrl':BASE+'ecosystem/'+filename,'encodingFormat':'application/json'} for name,filename in [('Catalogue registry','catalogues.json'),('Graph registry','graphs.json'),('Semantic quality snapshot','quality.json')])
    return ''.join('<li>'+link('ecosystem/'+slug+'.html',title,True).replace('>'+html.escape(title), '>'+icon(slug)+html.escape(title), 1)+'</li>' for slug,title in DASHBOARDS), footer, parts
