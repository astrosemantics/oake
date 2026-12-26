# OAKE Semantic Architecture

## Purpose

This document describes the semantic architecture of the Ontology for the Astronomical Knowledge Ecosystem (OAKE).

OAKE distinguishes the lightweight ontology from the broader semantic integration framework and the federated knowledge graphs that apply it.

Its architecture defines how ontologies, controlled vocabularies, knowledge graphs, alignments and applications can work together to support semantic interoperability across the astronomy ecosystem.

This document focuses on the roles and relationships of these components. Detailed modelling decisions are described in the OAKE Modelling Principles and in the conceptual model.

---

## Architectural overview

OAKE is organised around several complementary semantic components.

```mermaid
flowchart TB

    F[OAKE Semantic Framework]

    F --> P[Modelling Principles]
    F --> C[Conceptual Model]
    F --> A[Semantic Alignments]

    C --> O[Ontologies]
    C --> V[Controlled Vocabularies]

    O --> K[Knowledge Graphs]
    V --> K
    A --> O
    A --> K

    R[External directories and datasets] --> I[Integration and validation]
    A --> I
    I --> K
    K --> S[Applications and Services]
```

The framework provides common principles and architectural guidance.

Ontologies define conceptual structures and semantic relationships.

Controlled vocabularies provide shared terminology and classifications.

Knowledge graphs contain domain-specific entities and statements.

Applications and services consume these semantic resources.

---

## Architectural principles

The semantic architecture follows the OAKE Modelling Principles.

In particular, it is designed to:

- reuse existing semantic artefacts before creating new ones;
- maintain a small and stable conceptual core;
- support independently maintained modules;
- prefer controlled vocabularies for classifications;
- separate conceptual models, terminology and instance data;
- preserve provenance and traceability;
- enable gradual adoption;
- connect existing resources rather than replace them;
- prioritise actor discovery and cross-community relationships;
- validate integrated knowledge and preserve source provenance.

---

## Semantic framework

The OAKE semantic framework is the highest architectural level.

It does not correspond to a single RDF or OWL file.

It comprises:

- the project vision;
- the modelling principles;
- the conceptual model;
- competency questions;
- semantic alignments;
- ontology modules;
- controlled vocabularies;
- knowledge graphs;
- validation resources;
- documentation and examples.

The framework defines how these components should be developed and combined.

---

## Conceptual foundation

The conceptual foundation identifies a small number of concepts that recur throughout the astronomy ecosystem.

The current conceptual anchors are:

- Agent;
- Activity;
- Place;
- Time.

They correspond to four fundamental questions:

| Question | Concept |
|---|---|
| Who is involved? | Agent |
| What happens? | Activity |
| Where does it happen? | Place |
| When does it happen? | Time |

These are conceptual anchors rather than necessarily OAKE-defined OWL classes.

Their implementation should rely on existing semantic standards whenever possible.

The four historical anchors remain useful entry points, not an exhaustive or fixed class hierarchy. The v0.2.0 architecture review must also address organisations, projects, programmes, missions, networks and resources (physical, digital and semantic), their identities and contextual relationships. Organisations may act as agents; projects and programmes may involve multiple activities and agents over time. Resources may be produced, used, maintained or described by these actors and activities.

The following diagram is a target conceptual view, not a declaration of implemented OWL classes or properties.

```mermaid
flowchart TB
    A[People and organisations] --- P[Projects, programmes, missions and networks]
    A --- B[Activities]
    P --- B
    B --- R[Physical, digital and semantic resources]
    B --- C[Celestial objects and phenomena]
    R --- C
    X[Spatial and temporal context] -.-> B
    X -.-> R
    Y[Provenance and information qualification] -.-> A
    Y -.-> R
```

Reuse existing terms wherever suitable. The boundary between the shared foundation and specialised modules must be justified by competency questions across terrestrial and space-based astronomy, rather than by any single pilot. No new OAKE class or property is implied by this diagram.

---

## Semantic layers

OAKE distinguishes three primary semantic layers.

```mermaid
flowchart LR

    O[Ontologies]
    V[Controlled Vocabularies]
    K[Knowledge Graphs]

    O -->|define structures| K
    V -->|provide terminology| K
    O <-->|reference concepts| V
```

### Ontology layer

Ontologies define:

- classes;
- properties;
- semantic constraints;
- conceptual relationships;
- formal axioms.

The ontology layer should remain as lightweight as possible.

OAKE should not reproduce concepts already defined in widely adopted ontologies.

Preferred external resources currently include:

| Semantic need | Preferred resource |
|---|---|
| Agents and provenance | PROV-O |
| Organisations and affiliations | W3C ORG |
| People and agents | FOAF (candidate), PROV-O |
| Observations and sensors | SOSA/SSN (use the namespace of each reused term) |
| Spatial information | GeoSPARQL |
| Temporal information | OWL-Time |
| Datasets and data services | DCAT |
| General metadata | Dublin Core Terms |
| Ontology metadata | MOD |
| Controlled vocabularies | SKOS |

IVOA standards and semantic resources, UAT and WMO resources are additional candidates to assess for relevant astronomical, thematic and environmental needs. Their inclusion here does not establish a formal alignment or import.

OAKE-specific ontology terms should only be introduced when no suitable reusable term exists and when the need is supported by competency questions.

### Controlled vocabulary layer

Controlled vocabularies provide shared terminology for classifications that may evolve independently of the ontology.

Typical examples include:

- agent roles;
- organisation types;
- activity types;
- instrument categories;
- observation types;
- project types;
- certification types;
- operational statuses;
- astronomy domains.

SKOS should normally be used to represent these vocabularies.

A vocabulary concept may be used to qualify a generic relation without requiring a new OWL property or subclass.

For example:

```text
Agent
  └── hasRole → Role

Role
  ├── Operator
  ├── Owner
  ├── Maintainer
  ├── Publisher
  └── Certifier
```

This approach supports multilingual labels, vocabulary evolution and community-specific terminology.

### Knowledge graph layer

Knowledge graphs contain instances describing the astronomy ecosystem.

Examples include:

- observatories;
- organisations;
- instruments;
- observation campaigns;
- citizen-science projects;
- datasets;
- software;
- certifications;
- places;
- people;
- semantic artefacts.

Knowledge graphs should reuse the ontology and vocabulary layers but remain separate from them.

Different communities may therefore maintain distinct knowledge graphs while relying on the same semantic framework.

Examples could include:

- a knowledge graph of astronomy organisations;
- a knowledge graph of dark-sky certifications;
- a knowledge graph of amateur observatories in Brittany;
- a knowledge graph of TESS-W photometers (STARS4ALL);
- a knowledge graph of Allsky cameras and their associated actors;
- a knowledge graph of semantic resources used in astronomy.

---

## Semantic integration and federation

Actor discovery is a foundational priority. Existing directories, registries and knowledge graphs should be assessed for coverage, licensing, identifiers, update mechanisms and semantic compatibility. ORCID, ROR and Wikidata are candidate identity resources, not mandatory dependencies.

```mermaid
flowchart LR
    S[Source resources] --> M[Mappings and transformation]
    M --> R[Identity reconciliation]
    R --> V[SHACL validation]
    V --> G[Source-aware RDF graphs]
    G --> Q[Cross-graph queries]
```

Reuse source identifiers where appropriate and retain links to original records. Distinguish an actor from a record describing that actor, and distinguish identity from roles, affiliations and participation. Identity mappings require evidence; `owl:sameAs` is reserved for justified identity equivalence. Preserve conflicting assertions with their provenance rather than silently merging them. Named graphs and PROV-O are candidate mechanisms for source attribution. Record transformation versions and validation results where applicable. Respect licensing and personal-data constraints.

The initial v0.1.x pilots address selected TESS-W, Allsky and dark-sky scenarios. The v0.2.0 milestone consolidates the shared foundation, assesses all 50 existing competency questions and demonstrates interoperability across independently scoped graphs. FRIPON, GMN and professional or space-based infrastructure scenarios may test generality without requiring complete inventories. See [the roadmap](../ROADMAP.md) for sequencing.

Cross-graph queries may initially run over a locally assembled RDF dataset with explicit source boundaries. Remote federated queries are a distinct deployment option, not an existing service or release prerequisite. Neither a central triple store nor a public SPARQL endpoint is required. Each graph retains its own governance, identifiers, licence, release cycle and access conditions. Integration profiles should record compatible versions, mapping evidence, source freshness and coverage. Demonstrations must distinguish local assembly from live federation.

The existence and coverage of comparable federations must be assessed through the state-of-the-art review. External partnerships are not assumed.

---

## Modular architecture

OAKE is designed as a modular framework.

```mermaid
flowchart TB

    CORE[Conceptual Foundation]

    CORE --> OBS[Observation Module]
    CORE --> INS[Instrumentation Module]
    CORE --> ORG[Organisation Module]
    CORE --> CIT[Citizen Science Module]
    CORE --> EDU[Education Module]
    CORE --> DARK[Dark-Sky Module]
    CORE --> SEM[Semantic Artefacts Module]
```

A module may contain:

- ontology terms;
- alignments;
- competency questions;
- controlled vocabularies;
- SHACL shapes;
- examples;
- documentation.

Modules should remain independently maintainable.

They should reuse the conceptual foundation and external standards rather than directly depending on every other OAKE module.

Cross-module dependencies should be explicit, limited and justified.

---

## External semantic artefacts

OAKE is intended to integrate existing semantic artefacts.

These may include:

- ontologies;
- thesauri;
- taxonomies;
- code lists;
- identifier systems;
- knowledge graphs;
- metadata profiles;
- validation shapes.

External artefacts may be used in several ways:

### Direct reuse

An external class or property is used directly.

Example:

```turtle
ex:SomeOrganisation a org:Organization .
```

### Vocabulary reuse

An external SKOS concept is used as a classification value.

### Alignment

An OAKE or domain-specific concept is formally related to an external concept.

Possible alignment properties include:

- `owl:equivalentClass`;
- `owl:equivalentProperty`;
- `rdfs:subClassOf`;
- `rdfs:subPropertyOf`;
- `skos:exactMatch`;
- `skos:closeMatch`;
- `skos:broadMatch`;
- `skos:narrowMatch`;
- `skos:relatedMatch`.

Strong equivalence statements should only be used when semantic equivalence has been carefully verified.

### Mapping documentation

Where a formal RDF alignment would be too strong or premature, the relationship should be documented in the alignment documentation.

---

## Generic relations and qualified relations

OAKE should avoid creating a large number of narrowly specialised properties.

A generic relationship can instead be qualified using a role, relation type or intermediate entity.

For example, rather than defining separate properties such as:

```text
owns
operates
maintains
funds
coordinates
```

a qualified pattern may be used:

```mermaid
classDiagram

class Agent
class Involvement
class Entity
class Role

Agent --> Involvement : participatesThrough
Involvement --> Entity : concerns
Involvement --> Role : hasRole
```

This pattern can also support additional information such as:

- start and end dates;
- provenance;
- certainty;
- contractual context;
- source;
- responsible organisation.

Simple direct properties may still be used when they are already well defined in an existing ontology or when the relation is unambiguous and widely applicable.

---

## Provenance

Provenance should be considered throughout the architecture.

PROV-O should be used whenever appropriate to describe:

- who created or modified a resource;
- which activity generated a dataset;
- which source supported a statement;
- when an artefact was produced;
- which version was used;
- how a knowledge graph was derived.

Provenance may apply to:

- complete datasets;
- named graphs;
- individual entities;
- individual assertions.

The appropriate granularity depends on the use case.

---

## Temporal and spatial context

Time and place are cross-cutting concerns.

Temporal information should preferably use OWL-Time.

Spatial information should preferably use GeoSPARQL and established geographic identifiers.

Spatial entities may be linked to:

- coordinates;
- geometries;
- administrative areas;
- observing sites;
- named geographic features.

OAKE should avoid creating astronomy-specific representations of time or space unless a specialised requirement cannot be represented by existing standards. Terrestrial coordinates, orbital trajectories and celestial positions or footprints must not be conflated. Record reference frames, epochs, units, precision and transformations when relevant; evaluate IVOA resources for astronomical spatial and temporal needs rather than assuming GeoSPARQL alone is sufficient.

Distinguish event time, validity time, observation time, publication and retrieval time. Preserve original precision and historical states; missing dates do not establish continuity.

## Information qualification

Spatial context (MP16), temporal history (MP15), provenance (MP14) and information qualification (MP17) are cross-cutting dimensions, applied at the granularity required by each use case. Distinguish the state of a real-world entity from the state of its description or service. For example, an unavailable camera image is not proof of an inactive station.

Record uncertainty, completeness relative to a stated scope, validation status, freshness, conflicting claims and reuse conditions where relevant. Keep factual assertions, source records, inferred statements and curated interpretations distinguishable. Evaluate DQV and other reusable qualification patterns before introducing terms. Qualification does not imply that every assertion must be reified or every field mandatory.

---

## Metadata and FAIRness

Each semantic artefact should be described by appropriate metadata.

Metadata should include, where applicable:

- title;
- description;
- creator;
- contributor;
- publisher;
- licence;
- version;
- creation date;
- modification date;
- namespace;
- persistent identifier;
- preferred citation;
- language;
- status;
- dependencies;
- imported ontologies;
- distribution formats.

The metadata approach should reuse standards such as:

- Dublin Core Terms;
- DCAT;
- MOD;
- PAV;
- PROV-O;
- ADMS;
- VoID.

Semantic artefacts should be published through persistent and dereferenceable identifiers whenever possible.

---

## Validation

Validation is distinct from ontology semantics.

OWL describes semantic meaning and supports inference.

SHACL should be used to describe data quality expectations and application profiles.

Validation rules may specify:

- required properties;
- expected value types;
- cardinalities;
- controlled vocabulary membership;
- identifier patterns;
- spatial or temporal requirements;
- provenance and source identifier requirements for integration profiles;
- consistency of mappings and role or affiliation records.

SHACL validation does not establish real-world identity or factual accuracy. Identity reconciliation and source conflicts require separate checks. Missing information should not be interpreted as a negative assertion.

SHACL shapes should normally be maintained separately from ontology files.

Different applications may define different validation profiles while sharing the same ontology.

For v0.2.0, maintain a traceability matrix for all 50 existing competency questions, preserving their identifiers. Record requirements, modelling patterns, reference queries, fixtures, expected results and coverage limitations. Distinguish model gaps, missing data, query limitations and unsupported requirements. Use positive and negative fixtures where applicable and label synthetic data explicitly. Assess cross-graph queries against source-aware datasets. The [quality assurance policy](../QUALITY_ASSURANCE.md) defines the proposed release gates; the [multilingual policy](../MULTILINGUALISM.md) defines language coverage.

---

## Versioning and lifecycle

The components of OAKE have different expected rates of change.

| Component | Expected stability |
|---|---|
| Vision | Very high |
| Modelling principles | Very high |
| Conceptual model | High |
| Ontology core | High |
| Domain modules | Medium |
| Controlled vocabularies | Medium |
| SHACL profiles | Medium |
| Knowledge graphs | Variable and potentially rapid |
| Applications | Rapid |

Each published artefact should have an explicit version and status.

Possible statuses include:

- draft;
- experimental;
- candidate;
- stable;
- deprecated.

Breaking changes should be clearly documented.

Deprecated terms should remain identifiable and should point to their replacements when possible.

---

## Dependency management

Dependencies should be kept explicit and minimal.

An OAKE module should distinguish between:

- normative dependencies;
- optional dependencies;
- alignments;
- examples of reuse.

Importing a complete external ontology using `owl:imports` should not be automatic.

The implications of an import should be assessed, including:

- ontology size;
- reasoning complexity;
- availability;
- licensing;
- version stability;
- transitive dependencies.

Where appropriate, documentation or explicit term reuse may be preferable to importing a complete ontology.

---

## Distribution and publication

OAKE artefacts should be distributed in formats appropriate to their role.

Possible distributions include:

| Artefact | Possible formats |
|---|---|
| Ontology | Turtle, RDF/XML, JSON-LD, N-Triples, N3 |
| Controlled vocabulary | Turtle, JSON-LD, CSV |
| Knowledge graph | Turtle, TriG, N-Quads, JSON-LD |
| Validation profile | SHACL Turtle |
| Documentation | Markdown, HTML |
| Diagrams | Mermaid, SVG, PNG |

Human-readable documentation and machine-readable artefacts should be published together.

The registered OAKE W3ID namespace is:

```text
https://w3id.org/astrosemantics/oake/
```

The namespace is registered and published identifiers must remain stable. Versioning and compatibility follow the [governance policy](../GOVERNANCE.md).

---

## Repository organisation

The repository should reflect the semantic architecture.

```text
/
├── README.md
├── VISION.md
├── MODELLING_PRINCIPLES.md
├── ROADMAP.md
├── GOVERNANCE.md
├── CONTRIBUTING.md
├── MULTILINGUALISM.md
├── QUALITY_ASSURANCE.md
├── LICENCE
├── CITATION.cff
│
├── docs/
│   ├── semantic-architecture.md
│   ├── conceptual-model.md
│   ├── competency-questions.md
│   ├── semantic-alignments.md
│   ├── vocabulary-reuse.md
│   ├── ORSD.md
│   └── images/
│
├── ontology/
│   ├── core/
│   └── modules/
│
├── vocabularies/
│
├── mappings/          # proposed integration mappings
├── scripts/           # automation and reproducible transformations
├── shapes/
│
├── knowledge-graphs/
│
├── examples/
└── queries/
```

The exact structure may evolve as concrete artefacts are developed.

---

## Architectural workflow

The recommended development sequence is:

```mermaid
flowchart LR

    V[Vision]
    MP[Modelling Principles]
    CQ[Competency Questions]
    CM[Conceptual Model]
    AL[Alignments]
    IM[Implementation]
    VA[Validation]
    KG[Knowledge Graphs]

    V --> MP
    MP --> CQ
    CQ --> CM
    CM --> AL
    AL --> IM
    IM --> VA
    VA --> KG
```

This sequence is iterative rather than strictly linear.

Competency questions may reveal missing concepts.

Implementation may expose alignment problems.

Knowledge graphs may identify new vocabulary requirements.

Changes should nevertheless remain consistent with the vision and modelling principles.

---

## Relationship with other OAKE documents

This document should be read together with:

- `VISION.md`, which explains the long-term ambition of OAKE;
- `MODELLING_PRINCIPLES.md`, which defines the rules guiding modelling decisions;
- `docs/conceptual-model.md`, which describes the conceptual foundation;
- `docs/competency-questions.md`, which defines the questions OAKE should support;
- `docs/ORSD.md`, which specifies requirements;
- `docs/semantic-alignments.md` and `docs/vocabulary-reuse.md`, which document reused semantic artefacts and mappings;
- `ROADMAP.md`, which describes the planned development stages.

---

## Current status

The semantic architecture is an evolving design document. Target patterns introduced for v0.2.0 require implementation and validation; they do not describe an already deployed federation.

It is intended to guide the initial development of OAKE and will evolve through implementation, testing and community review.

Its purpose is not to fix the complete future architecture in advance, but to provide a coherent foundation for incremental development.
