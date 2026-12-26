<p align="center">
  <img src="docs/images/oake.png" alt="OAKE logo" width="800">
</p>

# OAKE – Ontology for the Astronomical Knowledge Ecosystem
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25158233-blue.svg)](https://doi.org/10.5281/zenodo.25158233)
[![Quality checks](https://github.com/astrosemantics/oake/actions/workflows/quality-checks.yml/badge.svg)](https://github.com/astrosemantics/oake/actions/workflows/quality-checks.yml)
[![Documentation](https://img.shields.io/badge/Documentation-WIDOCO-0B2455)](https://astrosemantics.github.io/oake/)

> A lightweight, multilingual semantic foundation for interconnecting the global astronomical knowledge ecosystem, designed around FAIR principles.

## Overview

Astronomy brings together professional observatories, space agencies, research infrastructures, amateur astronomers, citizen-science initiatives, educational institutions, public outreach organisations and environmental monitoring networks.

These communities produce, exchange and reuse a wide variety of knowledge resources, including observations, datasets, software, publications, educational materials, standards and services.

Much of this knowledge is distributed across heterogeneous catalogues, directories, databases and semantic resources. OAKE aims to federate, structure and interconnect these resources, with particular emphasis on bridging professional, amateur and participatory astronomy.

OAKE aims to act as semantic glue across terrestrial and space-based astronomy, rather than as an exhaustive ontology of astronomy. Rather than replacing existing resources, OAKE seeks to connect them, provide semantic representations where needed and address gaps in their coverage. The extent of these gaps will be assessed through an ongoing review of existing initiatives.

## Objectives

OAKE aims to:

- provide a lightweight, shared conceptual model of the astronomical knowledge ecosystem;
- reuse existing ontologies, vocabularies, persistent identifiers and knowledge graphs wherever possible;
- enable the semantic representation and integration of existing directories and other non-semantic resources;
- connect organisations, people, networks, projects, scientific programmes, missions, observation sites, instruments, activities and knowledge resources;
- support FAIR, interoperable knowledge graphs with explicit spatial and temporal context, provenance and information qualification;
- facilitate discovery and collaboration across professional, amateur and participatory astronomy.

## Foundational pillars

- **Semantic interoperability:** a lightweight, reuse-first foundation for connecting independently maintained ontologies, vocabularies and knowledge graphs.
- **Multilingualism:** comprehensive coverage and linguistic consistency across the 11 supported languages (English, French, Spanish, Arabic, Simplified Chinese, Russian, German, Italian, Portuguese, Japanese and Hindi).
- **FAIRness and ontology engineering excellence:** quality, traceability, logical consistency, reproducibility and sustainable reuse by design, beyond automated FAIR assessment scores.

These pillars guide ongoing development; they are not claims of complete implementation or validation.

## Approach

OAKE envisages three complementary components:

- **Ontology:** a shared semantic model, following a reuse-first approach.
- **Semantic integration:** mappings and transformations connecting heterogeneous source resources while preserving their provenance.
- **Federated knowledge graphs:** interconnected representations of the astronomical ecosystem, built progressively through concrete use cases and community contributions, while preserving source identity, governance and autonomy. Federation is an architectural objective, not an already operational global query service.

An initial priority is to identify and connect existing descriptions of astronomical actors, organisations and networks, particularly in amateur and participatory astronomy. OAKE will focus on missing semantic representations and relationships rather than duplicating authoritative resources.

Existing standards and semantic resources, including PROV-O, SOSA/SSN, OWL-Time, GeoSPARQL, IVOA resources, the Unified Astronomy Thesaurus (UAT) and relevant WMO resources, are candidates for reuse or alignment according to demonstrated needs.

## Project status and roadmap

**Current status:** OAKE is under active development (alpha). The v0.2.0 milestone focuses on consolidating the foundational semantic architecture and knowledge graph interoperability.

- [Latest release](https://github.com/astrosemantics/oake/releases/latest)
- [Release history](CHANGELOG.md)
- [Release and publication procedure](RELEASING.md)
- [FAIRness assessment and improvement](FAIRNESS.md)
- [Usage and reuse guidelines](USAGE.md)

OAKE currently provides:

- A lightweight, modular and reuse-first OWL ontology.
- Multilingual labels and definitions in 11 languages.
- 50 competency questions (CQs) providing a requirements baseline for model development and validation.
- Automated OWL and SHACL validation.
- RDF distributions in Turtle, RDF/XML, JSON-LD, N-Triples and Notation3.
- A persistent ontology URI and multilingual WIDOCO documentation.
- FAIR-oriented metadata and a FAIRness dashboard with historical assessment records.

Three pilot use cases support its development:

- **Allsky:** distributed all-sky camera networks.
- **TESS-W / STARS4ALL:** sky brightness monitoring.
- **Dark Sky:** dark sky recognition programmes and designated places.

## Current development priorities

The v0.2.0 milestone addresses three complementary workstreams:

- [#173 — Foundational semantic architecture and knowledge graph interoperability](https://github.com/astrosemantics/oake/issues/173): audit all 50 existing CQs, consolidate generic modelling patterns and demonstrate cross-graph interoperability.
- [#174 — Multilingual coverage and linguistic consistency](https://github.com/astrosemantics/oake/issues/174): establish comprehensive multilingual requirements, coverage checks and translation quality practices.
- [#175 — FAIRness and ontology engineering quality assurance](https://github.com/astrosemantics/oake/issues/175): establish a documented quality framework, reproducible assessments and release quality gates.

The existing pilots serve as validation scenarios for a generic foundation, rather than defining the limits of the core. Further thematic knowledge graphs will be developed progressively in accordance with the roadmap.

## Access and discovery

- Persistent ontology URI: https://w3id.org/astrosemantics/oake/
- [OntoPortal-Astro](https://ontoportal-astro.eu/ontologies/OAKE)
- [Versioned releases](https://github.com/astrosemantics/oake/releases)
- [Multilingual ontology documentation](https://astrosemantics.github.io/oake/)

## Project documentation

- [Long-term vision](VISION.md)
- [Modelling principles](MODELLING_PRINCIPLES.md)
- [Semantic architecture](docs/semantic-architecture.md)
- [Scientific and technical documentation](docs/README.md)
- [Development roadmap](ROADMAP.md)
- [Governance](GOVERNANCE.md)

## Contributing

OAKE is an open initiative under active development. Contributions, comments and discussions are welcome from professional and amateur astronomers, citizen-science communities, network coordinators and Semantic Web practitioners.

Potential contributions include identifying reusable resources, proposing use cases, reviewing semantic models, developing mappings and contributing knowledge graphs for existing astronomical networks.

See [GOVERNANCE.md](GOVERNANCE.md) for the project governance framework.

## License

OAKE is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0).

SPDX identifier: `CC-BY-4.0`

## Acknowledgements

OAKE has benefited from discussions, guidance and contributions from members of the astronomy, Semantic Web and knowledge engineering communities.

See [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) for details.
