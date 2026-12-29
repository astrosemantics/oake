"""Generate multilingual discovery metadata for OAKE documentation."""

import html
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from rdflib import Namespace, URIRef, OWL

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
    from ecosystem_portal import write_dashboards
    from portal_icons import icon
    dashboard_links, _, parts = write_dashboards(output, version, doi, concept)
    metadata['@graph'][0]['hasPart'] = parts
    payload = json.dumps(metadata, ensure_ascii=False, indent=2).replace('<', '\\u003c')
    from homepage_locale import translations
    from ecosystem_portal import DASHBOARDS, ROOT
    locales = translations()
    for lang in LANGUAGES:
        locales[lang].update(title=localized_value(graph, DCTERMS.title, lang),
                             description=localized_value(graph, DCTERMS.description, lang))
    locale_payload = json.dumps(locales, ensure_ascii=False).replace('<', '\\u003c')
    def tr(key):
        return f'<span data-i18n="{key}">{escape(locales["en"][key])}</span>'
    options = ''.join(f'<option value="{lang}" lang="{language_tag(lang)}">{escape(languages[lang])}</option>' for lang in LANGUAGES)
    docs = ''.join(f'<li data-doc="{lang}"><a lang="{language_tag(lang)}" hreflang="{language_tag(lang)}" href="{page_url(lang)}">{tr("docs")}</a></li>' for lang in LANGUAGES)
    downloads = ''.join(f'<li><a href="{BASE_URL + filename}" type="{mime}" title="{filename} — {mime}" aria-label="{filename} — {mime}">{Path(filename).suffix}</a></li>' for filename, mime in DISTRIBUTIONS)
    folder = output / 'ecosystem'
    cats = json.loads((folder / 'catalogues.json').read_text())['catalogues']
    graphs = json.loads((folder / 'graphs.json').read_text())['graphs']
    cq = json.loads((folder / 'quality.json').read_text())['development_cq_checkpoint']['status']
    assessments = json.loads((ROOT / 'data/fairness/latest.json').read_text())['assessments']
    scores = ' · '.join(f'{escape(a["evaluator"])} <strong>{a["reported_percentage"]:g}%</strong> (v{escape(a["ontology_version"])})' for a in assessments if a.get('reported_percentage') is not None)
    summaries = {'releases': '<strong>v'+escape(version)+'</strong>', 'fairness': scores,
                 'registries': f'<strong>{sum(c["status"]=="registered" for c in cats)}</strong> {tr("registered")} · <strong>{sum(c["status"]=="pending" for c in cats)}</strong> {tr("pending")}',
                 'graphs': f'<strong>{sum(g["status"]=="documentary development pilot" for g in graphs)}</strong> {tr("pilot")}',
                 'quality': f'<strong>{len(cq["T"])}/{sum(map(len,cq.values()))}</strong> {tr("demonstrated")} · {tr("development")}'}
    dashboard_links = ''.join(f'<li><a href="ecosystem/{slug}.html" target="_blank" rel="noopener noreferrer">{icon(slug)}{tr(slug)}<small>{summaries[slug]}</small></a></li>' for slug,_ in DASHBOARDS)
    (output / 'assets/homepage.js').write_bytes(Path(__file__).with_name('homepage.js').read_bytes())
    alternates = '\n'.join(f'<link rel="alternate" type="{mime}" href="{BASE_URL + filename}">' for filename, mime in DISTRIBUTIONS)
    cq_url = f'https://github.com/astrosemantics/oake/blob/v{version}/docs/competency-questions.md'
    status = localized_value(graph, Namespace("https://w3id.org/mod#").status, 'en')
    if not status:
        status = str(graph.value(URIRef(ONTOLOGY_URI), Namespace("https://w3id.org/mod#").status) or '')
    status_badge = f'<span>{escape(status.capitalize())}</span>' if status else ''
    version_iri = graph.value(URIRef(ONTOLOGY_URI), OWL.versionIRI)
    def badge(key, url):
        url = escape(str(url))
        return f'<a href="{url}" title="{url}">{icon("link")}{tr(key)}</a>'
    identifiers = badge("uri", ONTOLOGY_URI)
    if isinstance(version_iri, URIRef):
        identifiers += badge("version_iri", version_iri)
    identifiers += badge("release_doi", f"https://doi.org/{doi}") + badge("concept_doi", f"https://doi.org/{concept}")
    repo = 'https://github.com/astrosemantics/oake'
    text = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(name)} (OAKE)</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{BASE_URL}">
{alternates}
<script type="application/ld+json">{payload}</script>
<link rel="stylesheet" href="assets/portal.css">
<script type="application/json" id="home-locales">{locale_payload}</script>
<script src="assets/homepage.js" defer></script>
</head><body class="homepage"><main>
<div class="language-picker"><label for="home-language">{icon("registries")}{tr("language")}</label> <select id="home-language">{options}</select></div><header><h1 data-i18n="title">{escape(name)}</h1><div class="hero"><img src="assets/oake.png" alt="OAKE — Ontology for the Astronomical Knowledge Ecosystem"><div>
<div class="badges"><a href="{repo}/releases/tag/v{escape(version)}">{tr("version")} {escape(version)}</a>{status_badge}<a href="{license_url}">CC BY 4.0</a></div><div class="badges identifier-badges">{identifiers}</div></div></div>
<p data-i18n="description">{escape(description)}</p></header>
<section class="card quick-access"><div class="doc-access">{icon("docs")}<ul class="docs">{docs}</ul></div><div class="rdf-access"><h2>{icon("downloads")}{tr("downloads")}</h2><ul class="downloads">{downloads}</ul></div></section>
<section class="card"><h2>{icon("resources")}{tr("resources")}</h2><ul class="resources">
<li><a href="{repo}">{icon("github")}{tr("repository")}</a></li>
<li><a href="{repo}/blob/main/ROADMAP.md">{icon("roadmap")}{tr("roadmap")}</a></li>
<li><a href="{repo}/blob/main/LICENCE">{icon("license")}{tr("license")}</a></li>
<li><a href="{repo}/blob/main/CONTRIBUTING.md">{icon("contributing")}{tr("contributing")}</a></li>
<li><a href="{escape(cq_url)}">{icon("cq")}{tr("cq")}</a></li>
</ul></section>
<section class="card dashboard-card"><h2>{icon("dashboards")}{tr("dashboards")}</h2><ul class="resources dashboard-links">{dashboard_links}</ul><small class="dashboard-note">{tr("english")}</small></section>
</main></body></html>'''
    (output / 'index.html').write_text(text, encoding='utf-8')
