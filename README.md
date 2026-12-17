<p align="center">
  <img src="docs/images/oake.png" alt="OAKE logo" width="800">
</p>

# OAKE
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25158233-blue.svg)](https://doi.org/10.5281/zenodo.25158233)
[![Quality checks](https://github.com/astrosemantics/oake/actions/workflows/quality-checks.yml/badge.svg)](https://github.com/astrosemantics/oake/actions/workflows/quality-checks.yml)
[![Documentation](https://img.shields.io/badge/Documentation-WIDOCO-0B2455)](https://astrosemantics.github.io/oake/)

**Ontology for the Astronomical Knowledge Ecosystem**

> A semantic foundation for connecting the worldwide astronomy ecosystem.

## Overview

Astronomy brings together professional observatories, space agencies, research infrastructures, amateur astronomers, citizen-science initiatives, educational institutions, public outreach organisations and environmental monitoring networks.

These communities produce, exchange and reuse a wide variety of knowledge resources, including observations, datasets, software, publications, educational materials, standards and services.

Much of this knowledge is distributed across heterogeneous catalogues, directories, databases and semantic resources. OAKE aims to federate, structure and interconnect these resources, with particular emphasis on bridging professional, amateur and participatory astronomy.

Rather than replacing existing resources, OAKE seeks to connect them, provide semantic representations where needed and address gaps in their coverage. The extent of these gaps will be assessed through an ongoing review of existing initiatives.

## Objectives

OAKE aims to:

- provide a lightweight, shared conceptual model of the astronomical knowledge ecosystem;
- reuse existing ontologies, vocabularies, persistent identifiers and knowledge graphs wherever possible;
- enable the semantic representation and integration of existing directories and other non-semantic resources;
- connect organisations, people, networks, scientific programmes, observation sites, instruments and knowledge resources;
- support FAIR, interoperable knowledge graphs with documented provenance;
- facilitate discovery and collaboration across professional, amateur and participatory astronomy.

## Approach

OAKE envisages three complementary components:

- **Ontology:** a shared semantic model, following a reuse-first approach.
- **Semantic integration:** mappings and transformations connecting heterogeneous source resources while preserving their provenance.
- **Federated knowledge graphs:** interconnected representations of the astronomical ecosystem, built progressively through concrete use cases and community contributions.

An initial priority is to identify and connect existing descriptions of astronomical actors, organisations and networks, particularly in amateur and participatory astronomy. OAKE will focus on missing semantic representations and relationships rather than duplicating authoritative resources.

## Project status and roadmap

**Current status:** OAKE is under active development.

- [Latest release](https://github.com/astrosemantics/oake/releases/latest)
- [Release history](CHANGELOG.md)
- [Release and publication procedure](RELEASING.md)
- [FAIRness assessment and improvement](FAIRNESS.md)
- [Usage and reuse guidelines](USAGE.md)

OAKE currently provides:

- A lightweight, modular and reuse-first OWL ontology.
- Multilingual labels and definitions in 11 languages.
- 50 competency questions.
- Automated OWL and SHACL validation.
- RDF distributions in Turtle, RDF/XML and JSON-LD.
- Initial FAIR-oriented metadata.

Three pilot use cases support its development:

- **Allsky:** distributed all-sky camera networks.
- **TESS-W / STARS4ALL:** sky brightness monitoring.
- **Dark Sky:** dark sky recognition programmes and designated places.

Current development priorities include FAIRness improvement,
persistent identification, semantic interoperability,
community engagement and the development of thematic
knowledge graphs.

## Access and discovery

- Persistent ontology URI: https://w3id.org/astrosemantics/oake/
- [OntoPortal-Astro](https://ontoportal-astro.eu/ontologies/OAKE)
- [Versioned releases](https://github.com/astrosemantics/oake/releases)
- [Scientific and technical documentation](docs/README.md)
- [Development roadmap](ROADMAP.md)
- [Long-term vision](VISION.md)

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
