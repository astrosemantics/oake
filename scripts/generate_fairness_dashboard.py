#!/usr/bin/env python3
"""Generate the OAKE FAIR dashboard from archived assessments, offline."""
import argparse
import json
from pathlib import Path
from html import escape
import math

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {"O'FAIRe": 'ofaire', 'FOOPS!': 'foops'}
FOOPS_GROUPS = {
    'F': 'PURL1 URI1 VER1 VER2 URI2 OM1 FIND1 FIND2 FIND3'.split(),
    'A': 'CN1 FIND_3_BIS HTTP1'.split(),
    'I': 'RDF1 VOC1 VOC2'.split(),
    'R': 'DOC1 OM2 OM3 VOC3 VOC4 OM4.1 OM4.2 OM5.1 OM5.2'.split(),
}
NAMES = dict(zip('FAIR', ['Findable', 'Accessible', 'Interoperable', 'Reusable']))
COLORS = dict(zip('FAIR', ['#2563eb', '#0891b2', '#7c3aed', '#15803d']))


def num(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.')


def pct(a):
    return 100 * a['score'] / a['max_assessable']


def official(a):
    return a['reported_percentage']


def observed(a):
    return a['observed_at'] or 'Unknown'


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = content.encode('utf-8')
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)
        print(f'Updated {path}')


def txt(x, y, value, size=14, color='#334155', anchor='start', weight='normal'):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{escape(str(value))}</text>')


def rect(x, y, w, h, color, radius=5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>'


def svg(w, h, title, parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" font-family="Arial, sans-serif">\n'
            f'<title>{escape(title)}</title>\n{rect(0,0,w,h,"#f8fafc",12)}\n'
            + '\n'.join(parts) + '\n</svg>\n')


def card(a):
    p = official(a)
    value = pct(a) if p is None else p
    label = 'Calculated score' if p is None else 'Reported score'
    parts = [txt(24,32,a['evaluator'],20,weight='bold'),
             txt(24,83,f'{num(value)}%',42,'#1d4ed8',weight='bold'),
             txt(24,106,label), rect(24,120,352,12,'#e2e8f0'),
             rect(24,120,352*value/100,12,'#2563eb'),
             txt(24,157,f"{num(a['score'])} / {num(a['max_assessable'])} assessable points"),
             txt(24,180,f"OAKE v{a['ontology_version']} | {observed(a)}",12)]
    return svg(400,200,a['evaluator']+' score',parts)


def evolution(rows, name):
    # One latest observation per version, ordered by semantic version.
    versions = {}
    for a in rows:
        v = a['ontology_version']
        if v not in versions or (a['observed_at'] or '') >= (versions[v]['observed_at'] or ''):
            versions[v] = a
    rows = sorted(versions.values(), key=lambda a: tuple(map(int,a['ontology_version'].split('.'))))[-8:]
    w,h=720,300
    parts=[txt(24,30,name+' evolution',20,weight='bold')]
    for tick in range(0,101,25):
        y=240-1.8*tick
        parts += [txt(48,y+4,f'{tick}%',11,anchor='end'),f'<path d="M 60 {y} H 690" stroke="#cbd5e1"/>']
    step=630/max(1,len(rows))
    for i,a in enumerate(rows):
        x=60+step*(i+.5)
        val=official(a)
        calculated=val is None
        val=pct(a) if calculated else val
        y=240-1.8*val
        parts += [rect(x-18,y,36,240-y,'#64748b' if calculated else '#2563eb',3),
                  txt(x,y-8,f'{num(val)}%'+('*' if calculated else ''),12,anchor='middle'),
                  txt(x,260,'v'+a['ontology_version'],12,anchor='middle')]
    parts.append(txt(60,284,'* Calculated from recorded score; other values are evaluator-reported.',11))
    return svg(w,h,name+' historical scores',parts)


def principles(latest):
    parts=[txt(24,32,'FAIR principles',20,weight='bold'),txt(24,53,'Share of individual assessable points (not portal aggregates)',12)]
    for j,(name,a) in enumerate(latest.items()):
        parts.append(txt(24,83+j*175,name,16,weight='bold'))
        for i,k in enumerate('FAIR'):
            cs=[c for key,c in a['criteria'].items() if (key.startswith(k) if name=="O'FAIRe" else key in FOOPS_GROUPS[k])]
            score=sum(c['score'] for c in cs); maximum=sum(c['max1'] for c in cs)
            y=98+j*175+i*34
            parts += [txt(24,y+13,NAMES[k],13),rect(155,y,430,16,'#e2e8f0')]
            if maximum:
                parts += [rect(155,y,430*score/maximum,16,COLORS[k]),txt(600,y+13,f'{num(100*score/maximum)}%',13)]
            else:
                parts.append(txt(600,y+13,'N/A',13))
    return svg(720,420,'FAIR principles by evaluator',parts)


def audit_section(root, assessment):
    registry = json.loads((root / 'config/fairness-issues.json').read_text(encoding='utf-8'))
    questions = assessment['criteria']
    path = root / 'data/fairness/upstream-issues.json'
    tracked = json.loads(path.read_text())['issues'] if path.exists() else {}
    gaps = sum(q['max1'] > q['score'] + 1e-8 for q in questions.values())
    excluded = sum(k != 'F3Q1' and q['max1'] == 0 and q['max2'] > 0 for k, q in questions.items())
    def issue_link(key):
        ref = registry['issues'][key]
        record = tracked.get(key, {})
        history = record.get('history', []) if record.get('url') == ref['url'] else []
        state = history[-1]['state'] if history else 'unknown'
        suffix = ' (stale)' if history and record.get('collection_status') != 'available' else ''
        return f"[{ref['label']}]({ref['url']}) — {state}{suffix}"
    lines = ['', '## Assessment transparency and upstream feedback', '',
             f"Reviewed {registry['reviewed_at']} for OAKE v{registry['reviewed_version']}; [internal audit]({registry['internal_issue']}). Review statuses are curated scientific judgments, distinct from GitHub issue states. Official scores are unchanged.", '',
             f"**{len(registry['issues'])} upstream tickets · {gaps} assessable gaps · {excluded} non-assessable questions.**", '',
             '| Criterion | Current score / question maximum | Classification | Review status | OAKE action / evidence | Upstream references |',
             '| --- | --- | --- | --- | --- | --- |']
    for entry in registry['entries']:
        links = ' · '.join(issue_link(key) for key in entry['issues']) or '—'
        values = []
        for key in entry['criteria']:
            q = questions.get(key)
            values.append(f"{key}: {num(q['score'])}/{num(q['max1'])}" if q and key != 'R1' else f'{key}: —')
        if len(values) == 1:
            values = [values[0].split(': ', 1)[-1]]
        lines.append('| ' + ' | '.join([', '.join(entry['criteria']), '; '.join(values), entry['classification'], entry['status'], entry['action'] + ' ' + entry['evidence'], links]) + ' |')
    lines += ['', '### Upstream issue monitoring', '', 'GitHub states are observations, not proof of a fix. Last observed change is the collection time of the latest distinct API response; unavailable data are not inferred.', '', '[Machine-readable issue history](data/fairness/upstream-issues.json)', '', '| Issue | GitHub state | API updated at | Observed change | Collection |', '| --- | --- | --- | --- | --- |']
    for key, ref in registry['issues'].items():
        record = tracked.get(key, {})
        if record.get('url') != ref['url']:
            record = {}
        last = (record.get('history') or [{}])[-1]
        lines.append(f"| [{ref['label']}]({ref['url']}) | {last.get('state', 'unknown')} | {last.get('updated_at') or '—'} | {last.get('observed_at', '—')} | {record.get('collection_status', 'not collected')} |")
    if 'F3Q1' in questions:
        maximum = sum(q['max1'] for q in questions.values())
        lines += ['', '### Aggregate consistency', '',
                  f"Official MAX1: {num(assessment['max_assessable'])}. Sum of normalized question maxima: {num(maximum)}. Difference (question sum minus official): {num(maximum-assessment['max_assessable'])}. These are diagnostic values, not corrected official scores.", '',
                  'Reviewed v0.1.4 response: R1 portal maximum 5 versus question sum 8; I1 portal maximum 44 versus question sum 42. These historical discrepancies require upstream clarification.', '',
                  '### Questions excluded from the normalized assessable maximum', '',
                  '| Question | Theoretical question credits | Reason |', '| --- | ---: | --- |']
        for key, q in questions.items():
            if q['max1'] == 0 and q['max2'] > 0:
                reason = 'Alternative metadata pathway (F3Q2/F3Q3)' if key == 'F3Q1' else 'Not assessable in normalized report'
                lines.append(f"| {key} | {num(q['max2'])} | {reason} |")
        lines += ['', 'F3Q1 is an alternative pathway, not an additional missing credit. Question-level maxima need not sum to the official theoretical maximum.']
    return lines


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args(); root=args.root
    data=root/'data/fairness'
    history=json.loads((data/'history.json').read_text(encoding='utf-8-sig'))
    snapshot=json.loads((data/'latest.json').read_text(encoding='utf-8-sig'))
    if history['ontology'] != snapshot['ontology']:
        raise ValueError('Ontology mismatch')
    rows=history['assessments']; latest={a['evaluator']:a for a in snapshot['assessments']}
    if set(latest)!=set(TOOLS) or len(snapshot['assessments'])!=len(TOOLS):
        raise ValueError('Expected one latest assessment per evaluator')
    if any(a not in rows for a in latest.values()):
        raise ValueError('Latest assessment missing from history')
    assets=root/'docs/assets/fairness'
    charts={}
    for name,slug in TOOLS.items():
        charts[slug+'-score.svg']=card(latest[name])
        charts[slug+'-evolution.svg']=evolution([a for a in rows if a['evaluator']==name],name)
    charts['fair-principles.svg']=principles(latest)
    md=['# OAKE FAIRness dashboard','', '<!-- Generated by scripts/generate_fairness_dashboard.py. Do not edit manually. -->','',
        '[Roadmap](ROADMAP.md) · [Methodology and references](docs/fairness/methodology.md) · [History JSON](data/fairness/history.json) · [Latest JSON](data/fairness/latest.json)', '',
        '## FAIRness overview','',
        '![O\'FAIRe score](docs/assets/fairness/ofaire-score.svg) ![FOOPS! score](docs/assets/fairness/foops-score.svg)','',
        '| Evaluator | Version | Score | MAX1 | MAX2 | Share of MAX1 | Reported | Observed |','| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |']
    def row(a):
        p=official(a)
        return f"| [{a['evaluator']}]({a['source']}) | {a['ontology_version']} | {num(a['score'])} | {num(a['max_assessable'])} | {num(a['max_theoretical'])} | {num(pct(a))}% | {num(p)+'%' if p is not None else '—'} | {observed(a)} |"
    md.extend(row(latest[n]) for n in TOOLS)
    md += ['', '## FAIRness evolution','', '![O\'FAIRe evolution](docs/assets/fairness/ofaire-evolution.svg)','', '![FOOPS! evolution](docs/assets/fairness/foops-evolution.svg)','',
           'Charts show the latest archived observation per version (up to eight versions). A calculated historical percentage is marked with an asterisk.','',
           '## FAIR principles','', '![FAIR principles](docs/assets/fairness/fair-principles.svg)','',
           'Principle scores use individual assessable maxima. These can differ from the official O\'FAIRe aggregate maxima.','',
           '## O\'FAIRe targets','', '| Milestone | Target | Status |','| --- | ---: | --- |']
    p=official(latest["O'FAIRe"])
    for label,target in [('Initial baseline',59),('Short term',67),('Intermediate',70),('Long term',76)]:
        status='Unknown' if p is None else ('Reached' if p>=target else 'Open')
        md.append(f'| {label} | {target}% | {status} |')
    md += ['', '## Improvement opportunities','', 'Up to ten assessable gaps per evaluator, ranked by missing points within that evaluator. A gap does not necessarily imply an ontology defect.']
    for name in TOOLS:
        a=latest[name]
        gaps=sorted(((c['max1']-c['score'],k,c) for k,c in a['criteria'].items() if c['max1']-c['score']>1e-8),key=lambda t:(-t[0],t[1]))
        md += ['',f'### {name}','']
        if not gaps: md.append('No assessable gaps recorded.')
        else:
            md += ['| Criterion | Score | MAX1 | Gap |','| --- | ---: | ---: | ---: |']
            md.extend(f'| `{k}` | {num(c["score"])} | {num(c["max1"])} | {num(g)} |' for g,k,c in gaps[:10])
    md += audit_section(root, latest["O'FAIRe"])
    md += ['', '## Assessment history','', '<details>','<summary>All archived assessments</summary>','', '| Evaluator | Version | Score | MAX1 | MAX2 | Share of MAX1 | Reported | Observed |','| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |']
    md.extend(row(a) for a in rows)
    md += ['', '</details>','', '## Methodology','',
           '**MAX1**: global assessable maximum. **MAX2**: global theoretical maximum. Reported percentages are preserved, not recomputed. The two evaluators are independent and their scores must not be combined. Observation dates are not necessarily evaluation dates.','',
           'Historical O\'FAIRe entries use aggregated criteria; newer entries use individual questions. Global maxima may differ across releases and from sums of individual maxima.','',
           'See the [assessment methodology, governance notes and scientific references](docs/fairness/methodology.md). Ontology FAIRness is distinct from knowledge graph quality and does not establish third-party adoption.','']
    for filename,content in charts.items(): write(assets/filename,content)
    write(root/'FAIRNESS.md','\n'.join(md))


if __name__=='__main__':
    main()
