# OAKE Modelling Principles

## Purpose

This document defines the modelling principles that guide the development of the Ontology for the Astronomical Knowledge Ecosystem (OAKE).

These principles provide a common reference for all modelling decisions throughout the project. They aim to ensure consistency, interoperability, modularity and long-term sustainability.

Every new modelling decision should be evaluated against these principles.

---

# Overview

| Identifier | Principle |
|------------|-----------|
| MP1 | Reuse before creating |
| MP2 | Keep the conceptual core intentionally small |
| MP3 | Prefer modularity |
| MP4 | Prefer generic semantic relations |
| MP5 | Prefer controlled vocabularies |
| MP6 | Separate ontologies, vocabularies and knowledge graphs |
| MP7 | Model concepts, not applications |
| MP8 | Prefer semantic stability |
| MP9 | Justify every new concept |
| MP10 | Build an ecosystem, not an ontology |
| MP11 | Stable IRIs and multilingual annotations |
| MP12 | Connect rather than replace existing resources |
| MP13 | Prioritise actors and cross-community relationships |
| MP14 | Preserve provenance and validate integrated knowledge |
| MP15 | Preserve temporal history without overwriting facts |
| MP16 | Spatial context by design |
| MP17 | Qualify knowledge and assertions |
| MP18 | Requirements-driven semantic modelling |
| MP19 | FAIR by design |
| MP20 | Ontology engineering excellence |
| MP21 | Preserve knowledge graph autonomy |

---

# MP1 — Reuse before creating

## Statement

Reuse existing semantic artefacts, identifiers and knowledge resources whenever possible.

## Rationale

Widely adopted ontologies and standards should be preferred over creating new concepts. Assess existing directories, registries and knowledge graphs before minting identifiers or creating instance descriptions. Document reuse conditions and semantic gaps. Assess the meaning, scope, maturity, licensing, maintenance, version and logical consequences of candidate artefacts. Record whether terms are reused directly, aligned, imported or not adopted, and justify the decision.

## Examples

- PROV-O
- SOSA / SSN (use the namespace of the vocabulary defining each term; verify the selected specification version and address issue #10)
- W3C ORG
- GeoSPARQL
- OWL-Time
- DCAT
- SKOS
- MOD
- IVOA semantic resources
- Unified Astronomy Thesaurus (UAT)
- WMO semantic resources and controlled vocabularies

These examples are candidates for evaluation; listing them does not imply an existing alignment or import.

---

# MP2 — Keep the conceptual core intentionally small

## Statement

The OAKE Core should remain intentionally minimal.

## Rationale

Only concepts that are fundamental across the astronomy ecosystem belong in the conceptual core.

Domain-specific concepts should instead be introduced through specialised modules.

---

# MP3 — Prefer modularity

## Statement

Develop specialised domains as independent semantic modules.

## Rationale

A modular architecture simplifies maintenance, encourages reuse and allows communities to evolve independently while remaining interoperable. Document module boundaries, dependencies and shared modelling patterns. Domain modules and independently maintained knowledge graphs have distinct lifecycles (see MP21).

---

# MP4 — Prefer generic semantic relations

## Statement

Prefer a small number of generic semantic relations.

## Rationale

Avoid multiplying specialised ontology properties.

Whenever appropriate, refine semantics through controlled vocabularies rather than creating additional OWL properties.

---

# MP5 — Prefer controlled vocabularies

## Statement

Represent classifications using controlled vocabularies.

## Rationale

Types, roles, statuses and thematic categories should generally be modelled as SKOS concepts rather than ontology subclasses.

---

# MP6 — Separate ontologies, vocabularies and knowledge graphs

## Statement

Maintain a clear separation between conceptual models, terminology and instances.

## Rationale

Each semantic layer has a distinct purpose and lifecycle.

- Ontologies define concepts and relationships.
- Controlled vocabularies define terminology.
- Knowledge graphs contain domain instances.

---

# MP7 — Model concepts, not applications

## Statement

The ontology describes the real world rather than software implementations.

## Rationale

Application-specific constraints should not determine the conceptual model. Test generic patterns across professional, amateur, educational and citizen-science astronomy, including terrestrial and space-based activities. Software itself may be a resource described by the model.

---

# MP8 — Prefer semantic stability

## Statement

The conceptual model should evolve slowly.

## Rationale

Long-term stability is more valuable than short-term convenience.

Vocabulary terms and knowledge graphs are expected to evolve more rapidly than the conceptual core. Assess semantic compatibility before changes, preserve existing identifiers wherever possible, and document deprecations, replacements, migration paths and version-specific dependencies. Never silently redefine an existing term.

---

# MP9 — Justify every new concept

## Statement

Every new class or property must have a clear justification.

## Evaluation questions

Before introducing a new concept, ask:

- Does an equivalent already exist?
- Can an existing ontology be reused?
- Could this be represented using a controlled vocabulary?
- Is the concept fundamental?
- Does it support at least one competency question or another documented and validated requirement?
- Is the proposed term needed in the core or in a specialised module?
- Can its intended semantics and consequences be tested?

---

# MP10 — Build an ecosystem, not an ontology

## Statement

OAKE aims to support a semantic ecosystem rather than developing an isolated ontology.

## Rationale

The objective is to enable ontologies, controlled vocabularies and knowledge graphs to interoperate through a coherent conceptual framework. OAKE acts as semantic glue, not as an exhaustive ontology of astronomy. MP12 addresses integration of existing resources; MP21 addresses the autonomy of participating graphs.

---

# MP11 — Stable IRIs and multilingual annotations

## Statement

Use stable, language-independent IRIs for semantic resources, and provide multilingual human-readable annotations.

## Rationale

An IRI identifies one concept regardless of the language used to display it. Do not create translated IRIs for the same concept. Prefer stable ASCII local names for OAKE-minted terms; use RDF language-tagged literals (BCP 47) for labels and definitions.

## Language policy (from v0.2.0)

- **Required** languages: English (`en`), French (`fr`), Spanish (`es`), Arabic (`ar`), Simplified Chinese (`zh-Hans`), Russian (`ru`), German (`de`), Italian (`it`), Portuguese (`pt`), Japanese (`ja`) and Hindi (`hi`).
- Provide labels and definitions for all OAKE-defined classes, properties and controlled vocabulary concepts in all eleven languages. Maintain equivalent translations of competency questions and multilingual generated ontology documentation.
- Prefer `rdfs:label` for labels and `rdfs:comment` for definitions/descriptions of OWL terms; use `skos:prefLabel` and `skos:definition` as appropriate for SKOS concepts.
- Use Unicode/UTF-8 source files and validate BCP 47 language tags. Translations of external terms must be clearly attributed and must not be presented as official translations unless verified.
- Maintain a shared terminology glossary and preserve semantic equivalence across languages. Record translation provenance and distinguish machine-generated, human-reviewed and validated translations.
- Measure coverage separately for labels, definitions and other required content, by language and artefact. Measure linguistic review status independently of completeness.
- Define the coverage and progressive translation of manually maintained documentation explicitly; English may remain the reference language for development, but not the sole language of access.
- Automate completeness and regression checks. Document known linguistic limitations and do not silently publish unreviewed translations as validated.

The detailed multilingual policy and validation workflow are developed under issue #174. This policy supersedes the initial v0.1.0 language requirements for future releases.

## Identifier policy

The registered project namespace is `https://w3id.org/astrosemantics/oake/`, as documented in the project vision. The source repository is `https://github.com/astrosemantics/oake`. Confirm term IRI conventions, version IRIs and redirect behaviour before publication. Do not silently change existing identifiers.

This principle complements MP1 (reuse), MP6 (separation of layers) and MP8 (stability).


---

# MP12 — Connect rather than replace existing resources

## Statement

Federate existing knowledge resources and provide semantic representations where needed, rather than replacing their maintainers or duplicating authoritative descriptions.

## Rationale

Directories, registries and databases may contain valuable knowledge without RDF representations. Integration should use documented mappings and transformations, respect licences and preserve links to original records. Reuse persistent identifiers where appropriate; mint OAKE identifiers only when justified. Document mappings, their scope and provenance, and distinguish source descriptions from integration assertions. Establish identity before asserting equivalence; do not use `owl:sameAs` for uncertain matches.

---

# MP13 — Prioritise actors and cross-community relationships

## Statement

Provide a minimal shared model for actors, organisations, networks, projects, programmes, missions and their relationships across professional, amateur, educational and participatory astronomy.

## Rationale

Actors provide the foundation for connecting sites, instruments, activities and observations. Represent participation and roles in context rather than treating amateur and professional astronomy as disjoint domains. Reuse existing agent and organisation models where suitable. Use TESS-W, Allsky and other representative domains to test the model without allowing any single use case to dictate the core. Extend it only when competency questions and additional use cases justify changes.

---

# MP14 — Preserve provenance and validate integrated knowledge

## Statement

Make integrated knowledge traceable, maintainable and fit for reuse.

## Rationale

Federation must not obscure the origin, quality or limitations of source records. Preserve source identifiers, attribution, relevant dates, licensing and temporal validity where available. Distinguish source assertions from inferred or manually curated relationships. Document uncertain matches, conflicting claims, coverage gaps and update procedures. Include personal information only where appropriate and lawful.

Use explicit validation rules (such as SHACL where appropriate) to test graph quality independently of OWL inference. Missing information must not be interpreted as evidence that an entity or relationship does not exist. Completeness should be assessed against a documented scope rather than assumed globally. MP17 complements provenance with explicit qualification of information and assertions.

---

# MP15 — Preserve temporal history without overwriting facts

## Statement

Represent evolving facts as identifiable, sourced records with explicit temporal scope. Preserve prior records and distinguish real-world changes from corrections to descriptions.

## Rationale

Separate programme creation, award and renewal events, validity, withdrawal, source publication, source retrieval and graph generation. Apply PROV-O to identifiable information entities and activities, and OWL-Time to validity intervals where appropriate. Preserve original date precision (including year-only dates); never invent missing dates or infer continuity from snapshots. A missing end date does not establish current validity. Record revisions with `prov:wasRevisionOf` only when a revision relationship is supported. Apply this principle to affiliations, projects, missions, deployments, configurations, observations, statuses and territorial recognition, wherever temporal context is relevant.

---

# MP16 — Spatial context by design

## Statement

Represent spatial context wherever it is relevant to entities, activities, observations or relationships.

## Rationale

Support terrestrial locations, territories, moving platforms, space-based missions and celestial positions without assuming a single coordinate system. Distinguish observation location, instrument location and observed target. Preserve coordinate reference frames, epochs where relevant, spatial extent, precision and uncertainty when available. Reuse appropriate spatial standards and domain models, including GeoSPARQL and relevant IVOA resources, after evaluation. Do not invent coordinates or expose sensitive locations unnecessarily. Spatial context is cross-cutting, not a mandatory location for every entity.

---

# MP17 — Qualify knowledge and assertions

## Statement

Distinguish real-world entities and events from the information and assertions describing them, and qualify that information where necessary.

## Rationale

Represent source claims, uncertainty, accuracy, completeness, validation status, confidence and applicability when supported by evidence. Distinguish the operational status of an entity from the freshness or reliability of its description. Preserve conflicting claims without silently resolving them. Record the scope, method and evidence of quality assessments; do not invent confidence values. Evaluate existing qualification patterns and vocabularies such as DQV where applicable. Use statement-level qualification when required, without imposing a single representation on every assertion. MP14 addresses traceability and MP15 temporal history.

---

# MP18 — Requirements-driven semantic modelling

## Statement

Drive modelling decisions through documented requirements and competency questions, and validate their implementation reproducibly.

## Rationale

Maintain stable CQ identifiers and traceability from requirements to semantic patterns, terms, example data and tests. For v0.2.0, assess all 50 existing competency questions and provide documented patterns and reproducible query scenarios. Use reference SPARQL queries with expected results and appropriate positive and negative test cases. Distinguish OWL inference from SHACL validation and document the reasoning and data assumptions of tests. Missing source data is not a modelling failure; synthetic fixtures must be clearly identified. Assess cross-graph queries and representative domains to test genericity. Extend requirements when justified rather than renumbering existing questions. See issue #173.

---

# MP19 — FAIR by design

## Statement

Apply FAIR principles throughout the lifecycle of semantic artefacts and assess their applicability to associated knowledge graphs separately.

## Rationale

Ensure persistent identifiers, rich machine-readable metadata, discoverability, standard access protocols, appropriate licensing, provenance, documented reuse conditions and long-term preservation. FAIR does not necessarily mean unrestricted access. Evaluate applicable FAIR recommendations for semantic artefacts using documented evidence, including manual and hybrid assessments and requirements not covered by automated tools. FOOPS! and O'FAIRe are useful indicators, not proof of comprehensive compliance. Do not change semantics solely to improve scores. Document justified exceptions, limitations and prioritised improvements. See issue #175.

---

# MP20 — Ontology engineering excellence

## Statement

Apply rigorous, transparent and reproducible ontology engineering practices throughout development, maintenance and release management.

## Rationale

Document design decisions, semantic dependencies, modelling patterns and conceptual diagrams. Verify syntax, logical consistency, unintended inferences, applicable class satisfiability, data validation and semantic compatibility using suitable tools and documented assumptions. Maintain reproducible builds, versioned distributions, tests, review workflows and evidence of quality assessments. Establish release quality gates covering competency questions, interoperability, multilingual completeness, FAIRness and regression testing. Distinguish mandatory release criteria from longer-term improvements, and document any justified exceptions transparently. Encourage independent review and community contributions. The detailed assurance framework is developed under issue #175.

---

# MP21 — Preserve knowledge graph autonomy

## Statement

Enable independently developed and maintained knowledge graphs to interoperate without requiring centralisation or uniform internal models.

## Rationale

Preserve source identifiers, governance, licensing, access conditions and update cycles. Define shared integration patterns, documented mappings and appropriate validation profiles rather than imposing all local constraints on every graph. Support cross-graph discovery and queries through shared semantics and justified identity reconciliation. Integration may use distributed querying, materialised views or other documented mechanisms; no particular deployment architecture is mandated. Demonstrate interoperability between independently identifiable graphs before scaling integration. This principle complements MP10 (ecosystem) and MP12 (resource integration).

---

# Using these principles

The Modelling Principles are intended to guide every design decision.

Future documentation, discussions and pull requests may therefore refer to individual principles using their identifiers. Record applicable principles, supporting evidence and justified trade-offs for significant modelling decisions. Review these principles alongside [VISION.md](VISION.md) and [ROADMAP.md](ROADMAP.md).

Examples:

- "This proposal follows MP1 and MP5."
- "Introducing this class would conflict with MP2."
- "The proposed property should be reconsidered according to MP4."

---

