"""Generate multilingual discovery metadata for OAKE documentation."""

import html
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from rdflib import Namespace, URIRef

SCHEMA = Namespace("https://schema.org/")
DCTERMS = Namespace("http://purl.org/dc/terms/")

BASE_URL = "https://astrosemantics.github.io/oake/"
ONTOLOGY_URI = "https://w3id.org/astrosemantics/oake/"
LOGO_URL = BASE_URL + "assets/oake.png"

LANGUAGES = (
    "en", "fr", "es", "de", "it", "pt",
    "ru", "ar", "zh", "ja", "hi"
)


def language_tag(lang):
    return "zh-Hans" if lang == "zh" else lang


def page_url(lang):
    return BASE_URL + f"index-{lang}.html"


def localized_value(graph, predicate, lang):
    values = list(graph.objects(URIRef(ONTOLOGY_URI), predicate))

    for tag in (language_tag(lang), "en"):
        for value in values:
            if getattr(value, "language", None) == tag:
                return str(value)

    return ""


def customize_discovery_metadata(text, graph, lang, version, doi, concept):
    tag = language_tag(lang)
    url = page_url(lang)

    name = localized_value(graph, DCTERMS.title, lang)
    if not name:
        raise ValueError(f"{lang}: missing ontology title")

    title = name + " (OAKE)"
    description = localized_value(graph, DCTERMS.description, lang)
    disambiguation = localized_value(
        graph, SCHEMA.disambiguatingDescription, lang
    )
    summary = (
        disambiguation
        or localized_value(graph, DCTERMS.abstract, lang)
        or description
    )

    escape = html.escape

    # Replace the existing HTML title.
    text, count = re.subn(
        r"<title\b[^>]*>.*?</title>",
        lambda _: f"<title>{escape(title)}</title>",
        text,
        flags=re.I | re.S,
    )

    if count != 1:
        raise ValueError(f"{lang}: expected one HTML title")

    # Enrich the existing WIDOCO JSON-LD.
    pattern = (
        r'(<script\b[^>]*type=["\']application/ld\+json["\']'
        r'[^>]*>)(.*?)(</script>)'
    )

    matches = list(re.finditer(pattern, text, re.I | re.S))

    if len(matches) != 1:
        raise ValueError(f"{lang}: expected one JSON-LD block")

    match = matches[0]
    article = json.loads(match.group(2))

    article.update({
        "@id": url + "#documentation",
        "url": url,
        "name": title,
        "description": description,
        "inLanguage": tag,
        "image": LOGO_URL,
        "about": {"@id": ONTOLOGY_URI},
    })

    article.pop("@context", None)

    ontology = {
        "@type": "DefinedTermSet",
        "@id": ONTOLOGY_URI,
        "name": name,
        "alternateName": "OAKE",
        "description": description,
        "url": BASE_URL,
        "version": version,
        "identifier": [
            ONTOLOGY_URI,
            f"https://doi.org/{concept}",
        ],
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "image": LOGO_URL,
        "inLanguage": [language_tag(x) for x in LANGUAGES],
    }

    if disambiguation:
        ontology["disambiguatingDescription"] = disambiguation

    article["identifier"] = f"https://doi.org/{doi}"

    structured_data = {
        "@context": "https://schema.org",
        "@graph": [article, ontology],
    }

    payload = json.dumps(
        structured_data, ensure_ascii=False, indent=2
    ).replace("<", "\\u003c")

    text = (
        text[:match.start(2)]
        + payload
        + text[match.end(2):]
    )

    # HTML discovery and social sharing metadata.
    metadata = [
        f'<meta name="description" content="{escape(summary)}">',
        f'<link rel="canonical" href="{url}">',
    ]

    for code in LANGUAGES:
        metadata.append(
            f'<link rel="alternate" '
            f'hreflang="{language_tag(code)}" '
            f'href="{page_url(code)}">'
        )

    metadata.extend([
        f'<link rel="alternate" hreflang="x-default" '
        f'href="{page_url("en")}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="OAKE">',
        f'<meta property="og:title" content="{escape(title)}">',
        f'<meta property="og:description" content="{escape(summary)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{LOGO_URL}">',
    ])

    block = "\n<!-- OAKE DISCOVERY METADATA -->\n"
    block += "\n".join(metadata) + "\n"

    text, count = re.subn(
        r"</head>",
        lambda _: block + "</head>",
        text,
        flags=re.I,
    )

    if count != 1:
        raise ValueError(f"{lang}: expected one HTML head")

    return text


def write_sitemap(output):
    output = Path(output)

    namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", namespace)

    root = ET.Element(f"{{{namespace}}}urlset")

    for lang in LANGUAGES:
        entry = ET.SubElement(root, f"{{{namespace}}}url")
        ET.SubElement(entry, f"{{{namespace}}}loc").text = page_url(lang)

    ET.indent(root)

    ET.ElementTree(root).write(
        output / "sitemap.xml",
        encoding="utf-8",
        xml_declaration=True,
    )

# Published representations, including compatibility aliases.
DISTRIBUTIONS = (
    ('ontology.ttl', 'text/turtle'),
    ('ontology.owl', 'application/rdf+xml'),
    ('ontology.nt', 'application/n-triples'),
    ('ontology.jsonld', 'application/ld+json'),
    ('ontology.n3', 'text/n3'),
    ('ontology.xml', 'application/xml'),
    ('ontology.json', 'application/json'),
    ('ontology.txt', 'text/plain'),
)


def write_landing_page(output, graph, version, doi, concept, languages):
    """Publish a static discovery page for the tagged ontology release."""
    output = Path(output)
    name = localized_value(graph, DCTERMS.title, 'en')
    description = localized_value(graph, DCTERMS.description, 'en')
    if not name or not description:
        raise ValueError('Missing English ontology discovery metadata')
    escape = html.escape
    license_url = 'https://creativecommons.org/licenses/by/4.0/'
    for filename, _ in DISTRIBUTIONS:
        if not (output / filename).is_file():
            raise ValueError(f'Missing published distribution: {filename}')
    for lang in LANGUAGES:
        if not (output / f'index-{lang}.html').is_file():
            raise ValueError(f'Missing documentation: {lang}')
    encodings = [
        {'@type': 'MediaObject', 'contentUrl': BASE_URL + filename,
         'encodingFormat': mime}
        for filename, mime in DISTRIBUTIONS
    ]
    metadata = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': BASE_URL + '#page', 'url': BASE_URL,
         'name': name + ' (OAKE)', 'about': {'@id': ONTOLOGY_URI}},
        {'@type': 'DefinedTermSet', '@id': ONTOLOGY_URI, 'name': name,
         'alternateName': 'OAKE', 'description': description,
         'url': BASE_URL, 'version': version, 'license': license_url,
         'identifier': [ONTOLOGY_URI, f'https://doi.org/{concept}'],
         'subjectOf': {'@type': 'CreativeWork', 'url': f'https://doi.org/{doi}'},
         'inLanguage': [language_tag(x) for x in LANGUAGES],
         'encoding': encodings}
    ]}
    payload = json.dumps(metadata, ensure_ascii=False, indent=2).replace('<', '\\u003c')
    docs = '\n'.join(f'<li><a lang="{language_tag(lang)}" hreflang="{language_tag(lang)}" href="{page_url(lang)}">{escape(languages[lang])}</a></li>' for lang in LANGUAGES)
    downloads = '\n'.join(f'<li><a href="{BASE_URL + filename}" type="{mime}">{filename}</a><br>{mime}</li>' for filename, mime in DISTRIBUTIONS)
    alternates = '\n'.join(f'<link rel="alternate" type="{mime}" href="{BASE_URL + filename}">' for filename, mime in DISTRIBUTIONS)
    cq_url = f'https://github.com/astrosemantics/oake/blob/v{version}/docs/competency-questions.md'
    status = localized_value(graph, Namespace("https://w3id.org/mod#").status, 'en')
    if not status:
        status = str(graph.value(URIRef(ONTOLOGY_URI), Namespace("https://w3id.org/mod#").status) or '')
    status_badge = f'<span>{escape(status.capitalize())}</span>' if status else ''
    text = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(name)} (OAKE)</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{BASE_URL}">
{alternates}
<script type="application/ld+json">{payload}</script>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#f2f5fa;color:#172c4b;font:15px/1.45 system-ui,sans-serif}}
main{{max-width:1180px;margin:auto;padding:20px 24px}} a{{color:#164d83;overflow-wrap:anywhere}} a:hover{{color:#795000}} a:focus-visible{{outline:3px solid #a87516;outline-offset:3px}}
header,.card,footer{{background:white;border:1px solid #dce4ef;border-radius:12px;padding:16px 20px}}
header{{border-top:4px solid #b88a35}} .hero{{display:flex;align-items:center;gap:26px}} .hero img{{width:300px;max-width:100%;height:auto;flex-shrink:0}}
h1{{font-size:clamp(22px,2.4vw,32px);line-height:1.15;margin:0 0 12px}} header p{{margin:12px 0 0}} .badges{{display:flex;gap:8px;flex-wrap:wrap}} .badges>*{{background:#edf2f8;border-radius:5px;padding:4px 10px;font-weight:600}}
.grid{{display:grid;grid-template-columns:1fr 1.15fr;gap:14px;margin:14px 0}} h2{{font-size:17px;margin:0 0 10px}} ul{{list-style:none;padding:0;margin:0}} .docs,.downloads,.resources{{display:grid;gap:6px 10px}} .docs{{grid-template-columns:repeat(3,minmax(0,1fr))}} .downloads{{grid-template-columns:repeat(2,minmax(0,1fr))}} .docs a,.resources a{{display:block;background:#f2f6fb;padding:6px 9px;border-radius:5px}} .downloads li{{background:#f2f6fb;border-radius:5px;padding:5px 9px;font-size:12px;overflow-wrap:anywhere}} .downloads a{{font-size:14px;font-weight:600}} .resources{{grid-template-columns:repeat(4,minmax(0,1fr))}} footer{{margin-top:14px;padding:10px 20px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}} footer strong{{margin-right:8px}}
@media(max-width:760px){{main{{padding:12px}} .hero{{flex-direction:column;align-items:flex-start;gap:12px}} .grid{{grid-template-columns:1fr}} .resources{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:380px){{.docs,.downloads{{grid-template-columns:1fr 1fr}} .resources{{grid-template-columns:1fr}}}}
</style>
</head><body><main>
<header><div class="hero"><img src="assets/oake.png" alt="OAKE — Ontology for the Astronomical Knowledge Ecosystem"><div>
<h1>{escape(name)} (OAKE)</h1><div class="badges"><span>Version {escape(version)}</span>{status_badge}<a href="{license_url}">CC BY 4.0</a></div></div></div>
<p>{escape(description)}</p></header>
<div class="grid"><section class="card"><h2>Documentation</h2><ul class="docs">{docs}</ul></section>
<section class="card"><h2>RDF distributions</h2><ul class="downloads">{downloads}</ul></section></div>
<section class="card"><h2>Project resources</h2><ul class="resources">
<li><a href="{escape(cq_url)}">Competency questions</a></li>
<li><a href="{ONTOLOGY_URI}">Persistent ontology URI</a></li>
<li><a href="https://doi.org/{escape(doi)}">Release DOI</a></li>
<li><a href="https://doi.org/{escape(concept)}">Concept DOI</a></li>
<li><a href="https://github.com/astrosemantics/oake">Source repository</a></li>
<li><a href="https://github.com/astrosemantics/oake/releases/tag/v{escape(version)}">Release</a></li>
<li><a href="https://github.com/astrosemantics/oake/blob/main/FAIRNESS.md">FAIRness dashboard</a></li>
<li><a href="sitemap.xml">Sitemap</a></li></ul></section>
<footer><strong>Catalogues</strong><a href="https://lov.linkeddata.es/dataset/vocabs/oake">LOV</a><a href="https://ontoportal-astro.eu/ontologies/OAKE">OntoPortal-Astro</a><a href="https://fairsharing.org/9536">FAIRsharing</a></footer>
</main></body></html>'''
    (output / 'index.html').write_text(text, encoding='utf-8')
