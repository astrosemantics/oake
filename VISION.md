# OAKE Vision

## Why OAKE?

Astronomy has always been one of the most collaborative scientific disciplines. Professional observatories, space agencies, research infrastructures, universities, amateur astronomers, citizen-science initiatives, educational organisations and dark-sky programmes all contribute valuable knowledge, observations and expertise.

Over the past decades, the astronomy ecosystem has become increasingly rich and diverse. Alongside observations, it now includes datasets, software, publications, services, ontologies, controlled vocabularies, knowledge graphs and many other digital resources.

Although numerous semantic standards already exist, they have generally been developed independently to address specific communities or use cases. As a result, describing and connecting knowledge across the astronomy ecosystem remains difficult.

OAKE (Ontology for the Astronomical Knowledge Ecosystem) aims to address this challenge by providing a semantic framework for federating, structuring and interconnecting existing knowledge resources, including those that do not yet have a semantic representation. The extent to which existing initiatives already fulfil this role will be assessed through an ongoing review of the state of the art.

---

# Vision

OAKE aims to become an open, modular and community-driven semantic framework for the astronomy ecosystem.

Rather than replacing existing ontologies, OAKE promotes their coordinated reuse through common modelling principles, shared semantic practices and modular extensions.

Its ambition is to facilitate semantic interoperability between organisations, projects, infrastructures, instruments, observations, datasets, software, publications and other knowledge resources across professional, amateur, educational and citizen-science communities.

OAKE considers professional and amateur astronomy as parts of a single, interconnected astronomical ecosystem. Rather than modelling them as separate domains, it seeks to provide a common semantic framework through which their organisations, infrastructures, instruments, activities, data and knowledge resources can be described and connected.

OAKE is not limited to astronomical observations, instruments or data. Its scope is the broader astronomical knowledge ecosystem, including people, organisations, communities, activities, places, facilities, equipment, observations, data, knowledge resources and the networks and relationships that connect them.

The primary added value of OAKE lies in making these heterogeneous parts of the astronomical ecosystem semantically interoperable. Rather than replacing existing domain models, OAKE seeks to connect and reuse them within a coherent framework.

Spatial and temporal dimensions are transversal to this ecosystem. OAKE should support not only the description of where astronomical entities and activities are located, but also how they and their relationships evolve over time.

## A foundational priority: connecting astronomical actors

Organisations, people, communities, networks and scientific programmes form the foundation upon which instruments, activities, observations and knowledge resources can be connected.

OAKE therefore prioritises the semantic representation of these actors and their relationships, with particular attention to amateur and participatory astronomy and their connections with professional research.

Existing directories, registries, databases and knowledge graphs should be assessed before new descriptions are created. OAKE seeks to reuse persistent identifiers and authoritative descriptions, provide semantic representations where needed, and document gaps in coverage. It does not seek to replace existing directories or become their sole authority.

Completeness, robustness, provenance and semantic interoperability are complementary objectives. Source attribution, licensing, identity reconciliation, validation, temporal validity and update mechanisms should support trustworthy integration. Coverage and quality limitations should be made explicit. Personal information should be included only where appropriate and lawful.

---

# Guiding principles

OAKE is guided by a small number of fundamental principles.

- Reuse before creating, including existing identifiers, directories and knowledge graphs.
- Connect rather than replace authoritative resources.
- Preserve provenance and document uncertainty, coverage and reuse conditions.
- Keep the conceptual core intentionally small.
- Prefer generic semantic relations.
- Prefer controlled vocabularies over ontology proliferation.
- Separate ontologies, controlled vocabularies and knowledge graphs.
- Develop domain concepts through modular extensions.
- Promote FAIR principles.
- Encourage community-driven governance.
- Ensure long-term semantic stability.
- Bridge professional and amateur astronomy within a shared semantic ecosystem.
- Design for international, multilingual and cross-community reuse.

---

# Semantic architecture

OAKE distinguishes three complementary semantic layers.

## Ontologies

Ontologies define conceptual models and semantic relationships.

## Controlled vocabularies

Controlled vocabularies define classifications, roles, types and shared terminology.

Whenever appropriate, they should be represented using SKOS.

## Knowledge graphs

Knowledge graphs contain domain-specific instances built upon ontologies and controlled vocabularies.

Together, these three layers support semantic interoperability across the astronomy ecosystem.

## Semantic integration and federation

Beyond these semantic layers, OAKE envisages three complementary project components: the ontology and its associated vocabularies, integration mechanisms, and interconnected knowledge graphs.

Integration mechanisms may include mappings, transformations into RDF, identifier reconciliation and validation rules. They should enable heterogeneous resources to be connected while preserving their provenance and respecting their reuse conditions.

The resulting knowledge graphs should progressively support cross-source discovery and queries, without requiring every source to be centrally hosted. Federation is an architectural objective, not a claim that a federated query service is already operational.

---

# Scope

OAKE does not attempt to model astronomy from scratch.

Instead, it provides a stable semantic foundation for integrating existing semantic artefacts and supporting specialised domain modules.

Examples of thematic areas include:

- observations;
- instrumentation;
- organisations;
- citizen science;
- education and outreach;
- dark-sky initiatives;
- semantic artefacts.

## Progressive implementation

The first release (v0.1.0) is intended to establish a minimal shared model of actors, organisations, networks, sites and instruments, illustrated through TESS-W / STARS4ALL and the Allsky ecosystem initiated by Thomas Jacquin. These use cases should test the ability to connect existing descriptions and represent missing relationships. A complementary minimal dark-sky recognition scenario connects protection organisations, territorial labels and certifications to the observation ecosystem. Provenance and historical validity are cross-cutting requirements; comprehensive territorial inventories are deferred.

Subsequent maintenance releases should consolidate the model, documentation and alignments. FRIPON is envisaged as the next network use case, to test extensibility and connections between amateur and professional astronomy. Further extensions should be driven by demonstrated needs and community contributions rather than an exhaustive initial inventory.

See [ROADMAP.md](ROADMAP.md) for the development sequence.

---

# Community

OAKE is developed as an open scientific initiative.

The project aims to foster collaboration between experts in astronomy, ontology engineering, Semantic Web technologies and FAIR data management.

As the project matures, contributors from existing astronomy and semantic communities will be invited to participate in its technical development and governance.

Astronomy associations, federations, network coordinators, research infrastructures and directory maintainers are potential collaborators. Contributions may include identifying reusable resources, reviewing models, documenting source coverage, developing mappings and maintaining domain-specific knowledge graphs. These are opportunities for collaboration, not commitments from named organisations.

---

# Expected impact

OAKE aims to:

- improve interoperability between astronomy knowledge resources;
- facilitate the discovery and integration of semantic artefacts;
- encourage the reuse of existing standards;
- support FAIR knowledge graphs;
- improve the discoverability and semantic connectivity of astronomical actors;
- enable cross-source queries about organisations, networks, instruments and collaborations;
- strengthen links between professional and amateur astronomy;
- foster collaboration across the wider Semantic Web ecosystem.

---

# Current technical direction

OAKE currently explores the development of a lightweight conceptual core supported by existing semantic standards.

Rather than redefining universal concepts, OAKE seeks to build upon widely adopted ontologies and vocabularies such as PROV-O, SOSA/SSN (using the SOSA namespace for terms defined in SOSA), W3C ORG, GeoSPARQL, OWL-Time, DCAT and SKOS.

The project uses the following persistent namespace:

```
https://w3id.org/astrosemantics/oake/
```

Namespace and term stability should be maintained through documented governance and versioning policies.

---

# Long-term ambition

Beyond the development of a single ontology, OAKE aims to foster an open ecosystem of interoperable ontologies, controlled vocabularies and knowledge graphs for astronomy.

Its long-term ambition is to provide a stable, international and multilingual semantic foundation that enables professional and amateur astronomers, researchers, educators, observatories, organisations, citizen-science initiatives, software systems and knowledge infrastructures to describe, discover and connect astronomy knowledge in a consistent, interoperable and sustainable way.
