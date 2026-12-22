#!/usr/bin/env python3
"""Build OAKE Pages from the published ontology and the current citation metadata.

Only Chinese HTML is taken from the temporary language-normalized build.
RDF downloads are produced from the unmodified, tagged release.
"""
from pathlib import Path
import argparse
import html
import re
import runpy
import shutil
import subprocess
import tempfile
import zipfile
import yaml
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF
from discovery_metadata import customize_discovery_metadata, write_sitemap

ROOT = Path(__file__).resolve().parents[2]
LANGS = dict(en='English', fr='Français', es='Español', de='Deutsch', it='Italiano',
             pt='Português', ru='Русский', ar='العربية', zh='简体中文', ja='日本語', hi='हिन्दी')
NS = 'https://w3id.org/astrosemantics/oake/'
BASELINE = 'A semantic foundation for connecting the worldwide astronomy ecosystem.'
TITLE = 'Ontology for the Astronomical Knowledge Ecosystem (OAKE)'
NAV_PATTERN = r'<div\s+style=["\']float:\s*right;?["\']\s*>.*?</div>'
CSS = '''<style id="oake-doc-style">
.oake-language-nav{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:12px;margin-bottom:25px;font-size:14px;clear:both}
.oake-language-nav [aria-current="page"]{font-weight:bold;text-decoration:none}
.oake-logo{width:420px;max-width:100%;margin:20px 0 10px}
.oake-baseline{font-size:18px;font-style:italic;color:#0B2455;direction:ltr;unicode-bidi:isolate}
html[dir="rtl"] body,html[dir="rtl"] h1,html[dir="rtl"] h2,html[dir="rtl"] h3,html[dir="rtl"] h4{text-align:right!important}
html[dir="rtl"] .head h1{clear:both}
html[dir="rtl"] .head dd{margin-left:0;margin-right:2em}
html[dir="rtl"] a[href^="http"],html[dir="rtl"] code,html[dir="rtl"] pre,html[dir="rtl"] iframe{direction:ltr;unicode-bidi:isolate}
html[dir="rtl"] .backlink{float:left}
html[dir="rtl"] pre,html[dir="rtl"] code{text-align:left}
@media(prefers-color-scheme:dark){.oake-baseline{color:#9cb7df}}
</style>'''


def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def git_file(tag, name):
    return subprocess.check_output(['git', 'show', f'{tag}:{name}'], cwd=ROOT)


def replace_one(text, pattern, replacement, label):
    result, count = re.subn(pattern, lambda _: replacement, text, flags=re.I | re.S)
    if count != 1:
        raise ValueError(f'{label}: expected exactly one occurrence; found {count}')
    return result


def language_nav(current):
    links = []
    for code, name in LANGS.items():
        tag = 'zh-Hans' if code == 'zh' else code
        selected = ' aria-current="page"' if code == current else ''
        links.append(f'<a href="index-{code}.html" lang="{tag}" dir="auto"{selected}>{name}</a>')
    return '<nav class="oake-language-nav" aria-label="Languages" dir="ltr">' + ''.join(links) + '</nav>'


def customize(text, lang, props, version, year, doi, concept, editor, en):
    tag = 'zh-Hans' if lang == 'zh' else lang
    direction = 'rtl' if lang == 'ar' else 'ltr'
    text = replace_one(text, r'<html\b[^>]*>', f'<html lang="{tag}" dir="{direction}">', 'html root')
    text = replace_one(text, NAV_PATTERN, language_nav(lang), 'language navigation')
    logo = '<img src="assets/oake.png" alt="OAKE logo" class="oake-logo"><p class="oake-baseline" lang="en" dir="ltr">' + BASELINE + '</p>'
    text = replace_one(text, r'<img\b[^>]*favicon-256x256\.png[^>]*>', logo, 'logo')
    # Remove the obsolete architecture illustration from legacy releases.
    text = re.sub(
        r'<img\b[^>]*\bsrc=["\']https://raw\.githubusercontent\.com/astrosemantics/oake/[^"\s<>]+/docs/images/architecture/oake-overall-architecture\.svg["\'][^>]*>',
        '',
        text,
        flags=re.I
    )

    # Use the canonical semantic architecture illustration.
    pattern = r'https://raw\.githubusercontent\.com/astrosemantics/oake/[^"\s<>]+/docs/images/architecture/oake-semantic-architecture\.svg'
    text = re.sub(pattern, 'assets/oake-semantic-architecture.svg', text)

    count = len(re.findall(
        r'<img\b[^>]*\bsrc=["\']assets/oake-semantic-architecture\.svg["\']',
        text,
        flags=re.I
    ))
    if count != 1:
        raise ValueError(f'{lang}: expected exactly one architecture image; found {count}')
    text = replace_one(text, r'</head>', CSS + '\n</head>', 'head')
    cite = (f'<dd dir="ltr" lang="en">Piel, Steven ({year}). {TITLE}, version {version}. Zenodo. '
            f'<a href="https://doi.org/{doi}">https://doi.org/{doi}</a></dd>'
            f'<dt>Concept DOI:</dt><dd><a href="https://doi.org/{concept}">{concept}</a></dd>')
    labels = {props.get('citeAs', '').strip(), en.get('citeAs', '').strip()} - {''}
    if not labels:
        raise ValueError('citation label not available')
    # Preserve the localized label already emitted by WIDOCO.
    pat = r'(<dt>\s*(?:' + '|'.join(re.escape(x) for x in labels) + r')\s*</dt>)\s*<dd\b[^>]*>.*?</dd>'
    text, n = re.subn(pat, lambda m: m.group(1) + '\n' + cite, text, flags=re.S)
    if n != 1:
        raise ValueError(f'citation: expected one match, got {n}')
    intro, source, archive = editor['CONTENT'][lang]
    archive = archive.replace('0.1.1', version)
    refs = '\n'.join([
        f'- [{source}](https://github.com/astrosemantics/oake)',
        f'- [{archive} (Zenodo)](https://doi.org/{doi})',
        '- [OWL 2 Web Ontology Language](https://www.w3.org/TR/owl2-overview/)',
        '- [W3C Organization Ontology (ORG)](https://www.w3.org/TR/vocab-org/)',
        '- [PROV-O: The PROV Ontology](https://www.w3.org/TR/prov-o/)',
        '- [Time Ontology in OWL](https://www.w3.org/TR/owl-time/)',
        '- [SKOS Simple Knowledge Organization System](https://www.w3.org/TR/skos-reference/)',
    ])
    old = [{editor['placeholder'](props, key), editor['placeholder'](en, key)} - {''}
           for key in ('introPlaceHolder', 'referencesPlaceHolder')]
    text, results = editor['patch'](text, old, (intro, refs))
    if any(s.startswith('CHECK') for s in results):
        raise ValueError(f'editorial placeholders: {results}')
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jar', required=True, type=Path, help='WIDOCO 1.4.26 JAR with the five language resources already installed')
    parser.add_argument('--output', required=True, type=Path, help='New directory for the static site')
    args = parser.parse_args()
    jar, output = args.jar.resolve(), args.output.resolve()
    if output.exists():
        raise SystemExit(f'Output directory already exists: {output}')
    cff = yaml.safe_load((ROOT / 'CITATION.cff').read_text(encoding='utf-8'))
    version, doi = str(cff['version']), str(cff.get('doi', ''))
    date = str(cff['date-released'])
    concepts = [str(x['value']) for x in cff.get('identifiers', [])
                if x.get('type') == 'doi' and 'concept' in str(x.get('description', '')).lower()]
    if not re.fullmatch(r'\d+\.\d+\.\d+(?:[-.][A-Za-z0-9]+)*', version):
        raise ValueError('Unexpected release version in CITATION.cff')
    if len(concepts) != 1 or not all(re.fullmatch(r'10\.\d{4,9}/[A-Za-z0-9._;()/:-]+', x) for x in [doi, *concepts]) or doi == concepts[0]:
        raise ValueError('CITATION.cff must have distinct version and concept DOIs')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
        raise ValueError('Invalid date-released in CITATION.cff')
    concept, tag = concepts[0], 'v' + version
    print(f'Building published release {tag}, DOI {doi}', flush=True)
    official = git_file(tag, 'dist/oake.ttl')
    graph = Graph().parse(data=official.decode('utf-8-sig'), format='turtle')
    ontology = URIRef(NS)
    if (ontology, RDF.type, OWL.Ontology) not in graph or (ontology, OWL.versionIRI, URIRef(NS + version)) not in graph:
        raise ValueError('Tagged RDF does not match CITATION.cff version')
    editor = runpy.run_path(str(Path(__file__).with_name('oake-widoco-content.py')))
    with tempfile.TemporaryDirectory(prefix='oake-widoco-') as tmp:
        work = Path(tmp)
        canonical = work / 'oake.ttl'
        canonical.write_bytes(official)
        # Temporary input only: never copied to the output site.
        adapted = work / 'oake-zh.ttl'
        text, changes = re.subn(r'@zh-Hans\b', '@zh', official.decode('utf-8-sig'), flags=re.I)
        if not changes:
            raise ValueError('No zh-Hans annotations in the published ontology')
        adapted.write_text(text, encoding='utf-8')
        for name, source, langs in [('all', canonical, '-'.join(LANGS)), ('chinese', adapted, 'zh')]:
            run('java', '-Dfile.encoding=UTF-8', '-jar', str(jar), '-ontFile', str(source), '-outFolder', name,
                '-getOntologyMetadata', '-lang', langs, '-uniteSections', '-webVowl', '-rewriteAll', cwd=work)
        doc = work / 'all' / 'doc'
        zh = work / 'chinese' / 'doc' / 'index-zh.html'
        # Only HTML is transferred. Canonical provenance, WebVOWL and RDF stay in the main build.
        shutil.copyfile(zh, doc / 'index-zh.html')
        with zipfile.ZipFile(jar) as z:
            en = editor['properties'](z.read('widoco/en.properties'))

            for lang in LANGS:
                props = editor['properties'](z.read(f'widoco/{lang}.properties'))
                page = doc / f'index-{lang}.html'

                text = customize(
                    page.read_text(encoding='utf-8-sig'),
                    lang, props, version, date[:4],
                    doi, concept, editor, en
                )

                text = customize_discovery_metadata(
                    text, graph, lang, version, doi, concept
                )

                page.write_text(text, encoding='utf-8')
                print(f'{lang}: OK', flush=True)

        assets = doc / 'assets'
        assets.mkdir(exist_ok=True)
        for name, src in [('oake.png', ROOT / 'docs/images/oake.png'), ('oake-semantic-architecture.svg', ROOT / 'docs/images/architecture/oake-semantic-architecture.svg')]:
            shutil.copyfile(src, assets / name)
        # Use the exact tagged Turtle, and serialize the canonical graph for other download formats.
        (doc / 'ontology.ttl').write_bytes(official)
        for filename, fmt in [
            ('ontology.owl', 'xml'),
            ('ontology.nt', 'nt'),
            ('ontology.jsonld', 'json-ld'),
            ('ontology.n3', 'n3'),
        ]:
            graph.serialize(
                destination=str(doc / filename),
                format=fmt,
                encoding='utf-8'
            )

        # Additional representations for generic HTTP media types
        shutil.copyfile(doc / 'ontology.owl', doc / 'ontology.xml')
        shutil.copyfile(doc / 'ontology.jsonld', doc / 'ontology.json')
        shutil.copyfile(doc / 'ontology.nt', doc / 'ontology.txt')
        (doc / 'index.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=index-en.html"><title>OAKE documentation</title></head><body><a href="index-en.html">OAKE documentation</a></body></html>\n', encoding='utf-8')
        (doc / '.nojekyll').touch()
        write_sitemap(doc)
        for lang in LANGS:
            assert (doc / f'index-{lang}.html').is_file()
        if not (doc / 'webvowl').is_dir():
            raise ValueError('Missing WebVOWL output')
        shutil.copytree(doc, output)
    print(f'Complete: {output}', flush=True)


if __name__ == '__main__':
    main()
