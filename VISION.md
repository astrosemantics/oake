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

Its ambition is to facilitate semantic interoperability between people, organisations, projects, programmes, missions, networks, infrastructures, instruments, observations, datasets, software, publications and other knowledge resources across professional, amateur, educational and citizen-science communities, encompassing both terrestrial and space-based astronomy.

OAKE considers professional and amateur astronomy as parts of a single, interconnected astronomical ecosystem. Rather than modelling them as separate domains, it seeks to provide a common semantic framework through which their organisations, infrastructures, instruments, activities, data and knowledge resources can be described and connected.

OAKE is not limited to astronomical observations, instruments or data. Its scope is the broader astronomical knowledge ecosystem, including people, organisations, communities, activities, places, facilities, equipment, observations, data, knowledge resources and the networks and relationships that connect them.

The primary added value of OAKE lies in making these heterogeneous parts of the astronomical ecosystem semantically interoperable. Rather than replacing existing domain models, OAKE seeks to connect and reuse them within a coherent framework.

OAKE acts as semantic glue: a lightweight shared foundation through which independently developed knowledge graphs can be progressively connected, without replacing their domain models or requiring a single centralised graph.

Spatial context, temporal context, provenance and information qualification are cross-cutting dimensions of this ecosystem. They support the description of entities, activities, relationships and the information about them, wherever applicable.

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
- Apply FAIR principles by design and pursue excellence in ontology engineering throughout the project lifecycle.
- Validate modelling decisions against explicit requirements and competency questions.
- Treat spatial context, temporal context, provenance and information qualification as cross-cutting requirements.
- Encourage community-driven governance.
- Ensure long-term semantic stability.
- Bridge professional and amateur astronomy within a shared semantic ecosystem.
- Design for international, multilingual and cross-community reuse, with comprehensive coverage across all 11 supported languages.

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

## Cross-cutting semantic dimensions

- **Spatial context:** terrestrial and celestial locations, spatial extents, reference frames and spatial relationships.
- **Temporal context:** events, intervals, historical evolution and the validity of entities and relationships.
- **Provenance:** sources, responsible agents, methods, derivations and transformations.
- **Information qualification:** accuracy, uncertainty, completeness, validation status, currency and applicable reuse conditions.

The model should distinguish the entities and events being described from the information and assertions about them. Different sources may provide incomplete, conflicting or differently qualified descriptions of the same entity. Integration should preserve these distinctions rather than silently erase them.

Independently maintained knowledge graphs should retain their source identifiers, governance and domain-specific semantics. Shared patterns and justified mappings should enable interoperability without requiring identical internal models.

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
- professional observatories and space missions;
- celestial objects and astronomical or atmospheric phenomena;
- scientific projects, programmes and collaborations;
- semantic artefacts.

## Progressive implementation

The initial v0.1.x releases established a preliminary semantic foundation, with examples involving TESS-W / STARS4ALL, the Allsky ecosystem initiated by Thomas Jacquin, and dark-sky recognition. These examples provide a starting point for assessing shared modelling patterns, provenance and historical validity.

The v0.2.0 release prioritises consolidation of the foundational architecture, validation of all 50 existing competency questions, multilingual coverage and a comprehensive FAIRness and ontology engineering quality assurance framework. Allsky, INDI-Allsky, TESS-W and dark-sky recognition programmes serve as representative validation cases rather than as the boundaries of the conceptual model. Professional observatories, meteor observation networks and space missions provide additional scenarios for assessing genericity.

Subsequent releases should progressively connect specialised knowledge graphs, including those related to FRIPON and other astronomical communities. Large-scale population and operational federation should evolve according to demonstrated needs, source availability, reuse conditions and community contributions.

See [ROADMAP.md](ROADMAP.md) for the development sequence.

---

# Multilingualism and linguistic accessibility

Multilingualism is a permanent requirement of OAKE, not merely a documentation feature. OAKE aims to provide semantically equivalent labels, definitions, controlled vocabulary descriptions, competency questions and ontology documentation across all 11 supported languages. The coverage of manually maintained documentation should follow an explicit multilingual policy, with any limitations made visible.

Identifiers must remain language-independent. Translation completeness, terminology consistency and linguistic review status should be assessed separately. Authoritative multilingual terminology should be reused where appropriate, and community contributions should progressively improve linguistic accuracy.

---

# FAIRness and ontology engineering excellence

OAKE aims to be exemplary in the application of FAIR principles to semantic artefacts and in responsible ontology engineering. Automated assessments such as FOOPS! and O'FAIRe are valuable evidence, but their scores do not establish comprehensive FAIR compliance. Applicable recommendations, including those not assessed by existing tools, should be evaluated and documented.

Quality assurance should cover persistent identifiers, metadata, licensing, semantic consistency, justified reuse, documentation, provenance, versioning, reproducibility, governance, discoverability and long-term preservation. Ontology-level quality and FAIRness should be distinguished from the quality and FAIRness of individual datasets and knowledge graphs.

Each release should be subject to documented quality gates, supported by automated and manual evidence, with limitations and remaining improvements explicitly tracked. These commitments apply throughout the project lifecycle, beyond v1.0.0.

---

# Requirements-driven development and validation

Competency questions provide a traceable basis for assessing the adequacy of the semantic model. The v0.2.0 consolidation should address all 50 existing competency questions while preserving their identifiers. Future requirements should be driven by demonstrated needs and community feedback.

Documented semantic patterns, reference SPARQL queries, expected results and appropriate SHACL constraints should support reproducible validation and regression testing. The ability of the model to express and answer a question must be distinguished from the availability of real-world source data. Explicitly identified synthetic examples may complement sourced datasets.

Cross-graph interoperability should be demonstrated through representative queries spanning independently identifiable knowledge graphs. Validation should guide the introduction of new OAKE-specific terms only when existing semantic resources cannot adequately meet documented requirements.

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
- support FAIR knowledge graphs and high-quality semantic artefacts;
- improve multilingual access to astronomical knowledge;
- improve the discoverability and semantic connectivity of astronomical actors;
- enable cross-source queries about organisations, networks, instruments and collaborations;
- strengthen links between professional and amateur astronomy;
- foster collaboration across the wider Semantic Web ecosystem.

---

# Current technical direction

OAKE currently explores the development of a lightweight conceptual core supported by existing semantic standards.

Rather than redefining universal concepts, OAKE seeks to build upon widely adopted ontologies and vocabularies such as PROV-O, SOSA/SSN (using the SOSA namespace for terms defined in SOSA), W3C ORG, GeoSPARQL, OWL-Time, DCAT and SKOS.

Domain-specific resources, including IVOA standards and vocabularies, the Unified Astronomy Thesaurus (UAT) and relevant World Meteorological Organization (WMO) resources, should be evaluated for reuse and alignment. Their inclusion here identifies candidates for assessment, not a claim that all are already integrated.

The project uses the following persistent namespace:

```
https://w3id.org/astrosemantics/oake/
```

Namespace and term stability should be maintained through documented governance and versioning policies.

---

# Long-term ambition

Beyond the development of a single ontology, OAKE aims to foster an open ecosystem of interoperable ontologies, controlled vocabularies and knowledge graphs for astronomy.

Its long-term ambition is to provide a stable, international and multilingual semantic foundation that enables professional and amateur astronomers, researchers, educators, observatories, organisations, citizen-science initiatives, software systems and knowledge infrastructures to describe, discover and connect astronomy knowledge in a consistent, interoperable and sustainable way.

Success should be demonstrated through meaningful cross-domain interoperability, reproducible validation, multilingual accessibility, responsible FAIR practices and independent reuse, rather than the size of the ontology or automated assessment scores alone.
