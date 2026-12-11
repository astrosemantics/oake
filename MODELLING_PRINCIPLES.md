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

---

# MP1 — Reuse before creating

## Statement

Reuse existing semantic artefacts, identifiers and knowledge resources whenever possible.

## Rationale

Widely adopted ontologies and standards should be preferred over creating new concepts. Assess existing directories, registries and knowledge graphs before minting identifiers or creating instance descriptions. Document reuse conditions and semantic gaps.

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

A modular architecture simplifies maintenance, encourages reuse and allows communities to evolve independently while remaining interoperable.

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

Application-specific constraints should not influence the conceptual model.

---

# MP8 — Prefer semantic stability

## Statement

The conceptual model should evolve slowly.

## Rationale

Long-term stability is more valuable than short-term convenience.

Vocabulary terms and knowledge graphs are expected to evolve more rapidly than the conceptual core.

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
- Does it answer at least one competency question?

---

# MP10 — Build an ecosystem, not an ontology

## Statement

OAKE aims to support a semantic ecosystem rather than developing an isolated ontology.

## Rationale

The objective is to enable ontologies, controlled vocabularies and knowledge graphs to interoperate through a coherent conceptual framework.

---

# MP11 — Stable IRIs and multilingual annotations

## Statement

Use stable, language-independent IRIs for semantic resources, and provide multilingual human-readable annotations.

## Rationale

An IRI identifies one concept regardless of the language used to display it. Do not create translated IRIs for the same concept. Prefer stable ASCII local names for OAKE-minted terms; use RDF language-tagged literals (BCP 47) for labels and definitions.

## Initial language policy (v0.1.0)

- **Required** for every OAKE-defined class and property: English (`en`), French (`fr`) and Spanish (`es`) labels and definitions.
- **Targeted, non-blocking** labels: Arabic (`ar`), Simplified Chinese (`zh-Hans`), Russian (`ru`), German (`de`), Italian (`it`), Portuguese (`pt`), Japanese (`ja`) and Hindi (`hi`).
- Additional definitions in these eight languages are encouraged but not required for v0.1.0.
- Prefer `rdfs:label` for labels and `rdfs:comment` for definitions/descriptions of OWL terms; use `skos:prefLabel` and `skos:definition` as appropriate for SKOS concepts.
- Use Unicode/UTF-8 source files and validate BCP 47 language tags. Translations of external terms must be clearly attributed and must not be presented as official translations unless verified.
- Measure coverage separately for labels and definitions, by language and artefact. Do not silently generate unreviewed translations.

## Identifier policy

The registered project namespace is `https://w3id.org/astrosemantics/oake/`, as documented in the project vision. The source repository is `https://github.com/astrosemantics/oake`. Confirm term IRI conventions, version IRIs and redirect behaviour before publication. Do not silently change existing identifiers.

This principle complements MP1 (reuse), MP6 (separation of layers) and MP8 (stability).


---

# MP12 — Connect rather than replace existing resources

## Statement

Federate existing knowledge resources and provide semantic representations where needed, rather than replacing their maintainers or duplicating authoritative descriptions.

## Rationale

Directories, registries and databases may contain valuable knowledge without RDF representations. Integration should use documented mappings and transformations, respect licences and preserve links to original records. Reuse persistent identifiers where appropriate; mint OAKE identifiers only when justified. Establish identity before asserting equivalence; do not use `owl:sameAs` for uncertain matches.

---

# MP13 — Prioritise actors and cross-community relationships

## Statement

Provide a minimal shared model for actors, organisations, networks, programmes and their relationships across professional, amateur and participatory astronomy.

## Rationale

Actors provide the foundation for connecting sites, instruments, activities and observations. Represent participation and roles in context rather than treating amateur and professional astronomy as disjoint domains. Reuse existing agent and organisation models where suitable. Test the model with TESS-W and Allsky in v0.1.0; extend it only when competency questions and additional use cases justify changes.

---

# MP14 — Preserve provenance and validate integrated knowledge

## Statement

Make integrated knowledge traceable, maintainable and fit for reuse.

## Rationale

Federation must not obscure the origin, quality or limitations of source records. Preserve source identifiers, attribution, relevant dates, licensing and temporal validity where available. Distinguish source assertions from inferred or manually curated relationships. Document uncertain matches, conflicting claims, coverage gaps and update procedures. Include personal information only where appropriate and lawful.

Use explicit validation rules (such as SHACL where appropriate) to test graph quality independently of OWL inference. Missing information must not be interpreted as evidence that an entity or relationship does not exist. Completeness should be assessed against a documented scope rather than assumed globally.

---

# MP15 — Preserve temporal history without overwriting facts

## Statement

Represent evolving facts as identifiable, sourced records with explicit temporal scope. Preserve prior records and distinguish real-world changes from corrections to descriptions.

## Rationale

Separate programme creation, award and renewal events, validity, withdrawal, source publication, source retrieval and graph generation. Apply PROV-O to identifiable information entities and activities, and OWL-Time to validity intervals where appropriate. Preserve original date precision (including year-only dates); never invent missing dates or infer continuity from snapshots. A missing end date does not establish current validity. Record revisions with `prov:wasRevisionOf` only when a revision relationship is supported. Apply this principle to affiliations, deployments, configurations, statuses and territorial recognition.

---

# Using these principles

The Modelling Principles are intended to guide every design decision.

Future documentation, discussions and pull requests may therefore refer to individual principles using their identifiers.

Examples:

- "This proposal follows MP1 and MP5."
- "Introducing this class would conflict with MP2."
- "The proposed property should be reconsidered according to MP4."

---

