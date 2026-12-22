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