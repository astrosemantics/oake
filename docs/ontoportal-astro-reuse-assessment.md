# OntoPortal-Astro reuse assessment

Status: revised catalogue-level screening and maturity policy — 2026-12-11. Not a release decision.

## Purpose

OAKE acts as a semantic glue for the astronomical knowledge ecosystem, connecting and reusing existing semantic resources while addressing identified gaps through minimal, well-justified extensions.

OntoPortal-Astro is the preferred starting point for discovering astronomy-specific semantic artefacts. This does not preclude reuse of general-purpose or other domain resources. Reuse decisions must be justified by competency questions, the nature of the RDF terms, their semantics and their governance.

## Scope and evidence

The indexed ASTRO-filtered catalogue reports 20 displayed resources out of 21 portal resources. The current unfiltered catalogue did not expose its dynamic list to the retrieval tool and the public API could not be retrieved. The following 20 catalogue entries are identified; the remaining portal entry is not confirmed. STY (Semantic Types Ontology) appears in a development portal listing and is a candidate for the missing entry, not verified in the current production catalogue. No claim is made that this is a complete live inventory.

CQ references below refer to `docs/competency-questions.md` in `oake-main_202612111045.zip`; priorities are proposed by this assessment, not existing release commitments.

## Maturity and identifier stability policy

Maturity is independent of scientific relevance (P1–P3), technical quality, licensing and actual identifier persistence. A version number or a portal submission is not evidence of approval or stability.

| Code | Evidence | OAKE reuse policy |
|---|---|---|
| M1 | Published, governed resource; no draft warning in its authoritative register, or equivalent documented release process | Selective reuse after checking individual terms, licence and version; logical dependencies still require explicit review |
| M2 | Explicit preliminary/draft status, or documented unstable identifiers | Experimental references only; record source snapshot and evidence; no mandatory logical dependency |
| M3 | Release exists but governance, licence or term stability not established | Candidate references only; investigate before normative adoption or redistribution |
| MU | Resource or maturity not yet verified | Defer normative reuse |

M1 is not a guarantee of persistence. Track the exact term IRI, source version/date, retrieval date, licence, deprecation/replacement status, mapping review status, and where possible a checksum of the source distribution. Distinguish the canonical resource IRI, catalogue record IRI, and version-specific distribution. Use local durable identifiers for independently described physical entities when external identity is uncertain, and retain tentative external references via `rdfs:seeAlso`. Do not automatically rewrite HTTP/HTTPS, assert `owl:sameAs`, or infer physical hosting from SKOS hierarchy. Monitor external term changes, but never silently overwrite historical mappings.

## Inventory and proposed application

P1 = assess exact terms before freezing the relevant pilot patterns; P2 = useful when a pilot requires the corresponding metadata; P3 = defer until a use case warrants it.

| Acronym | Resource | Catalogue format | Proposed reuse | CQ candidates | Priority | Maturity |
|---|---|---|---|---|---|---|
| OBSF | Observation Facilities | OWL | Reconcile facility identifiers and assess facility classes and instrument links | 7, 13, 20, 30, 36, 41 | P1 | M2 — IVOA draft, 2026-06-09 |
| OBSI | Observation Instruments | OWL | Assess instrument identifiers, types and relations; reconcile with SOSA/SSN | 6, 11, 15, 20, 22, 37 | P1 | M3 — portal release 1.0.0; governance not verified |
| UAT | Unified Astronomy Thesaurus | SKOS | Thematic indexing of activities, resources and research domains | 4, 17, 28, 32, 38 | P1 | M3 — release governance and exact version to verify |
| IVOA_UAT | IVOA rendering of UAT | SKOS | Interoperability with VO thematic identifiers; do not duplicate UAT concepts locally | 4, 17, 38 | P1 | M1 — IVOA registry, 2026-01-02 |
| IVOASEM | IVOA Semantics | OWL | Evaluate vocabulary maintenance and annotation predicates when applicable | 39, 44 | P1 | M1 — IVOA registry, 2026-01-15 |
| MDL | Astronomy Thesaurus | SKOS | Complementary terminology and existing multilingual mappings | 4, 17, 28 | P2 | MU |
| CONTENT_LEVEL | IVOA Content levels for VO resources | OWL | Audience descriptors for relevant resources | 28, 38 | P2 | M1 — IVOA registry, 2016-08-17 |
| CONTENT_TYPE | IVOA Content types of VO resources | OWL | VO resource categorisation alongside DCAT | 28, 38 | P2 | M1 — IVOA registry, 2016-08-17 |
| IVOA_PRODTYPE | IVOA Product Types | SKOS | Astronomical data product categorisation | 10, 23, 38 | P2 | M1 — IVOA registry, 2026-01-15 |
| MESSENGERS | IVOA Messengers | OWL | Observational messenger classification | 5, 15 | P2 | M1 — IVOA registry, 2020-08-26 |
| IVOA_OBJ_TYPE | IVOA Object Types | OWL | Target type classification; not a new local object taxonomy | 5 | P2 | M2 — IVOA draft, 2020-10-06 |
| ASTROBJECT | EuroVOTech Astronomical Objects | OWL | Evaluate classes and properties when object descriptions are needed | 5 | P2 | MU |
| EPN_TARGCLASS | EPNcore Target Classes | SKOS | Solar-system target types for EPN-TAP interoperability | 5 | P3 | MU — EPNcore vocabulary status to verify |
| EPN_DATAPRODTYPE | EPNcore Dataproduct Types | SKOS | Planetary-science product metadata | 10, 38 | P3 | MU — EPNcore vocabulary status to verify |
| EPN_SPATFRAMTYPE | EPNcore Spatial Frame Types | SKOS | Coordinate system flavour of planetary data | 5, 10, 38 | P3 | MU — EPNcore vocabulary status to verify |
| EPN_PARTSPECTYPE | EPNcore Particle Spectral Types | OWL | Mass-spectrometry spectral metadata | 10, 15 | P3 | MU — EPNcore vocabulary status to verify |
| EPN_SPECGEOMTYPE | EPNcore Spectroscopy Geometry Types | OWL | Spectroscopic observing geometry | 10, 15 | P3 | MU — EPNcore vocabulary status to verify |
| REFFRAME | IVOA Reference Frames | OWL | Astronomical coordinate-frame metadata; distinct from terrestrial GeoSPARQL location | 5, 10, 38 | P3 | M1 — IVOA registry, 2022-02-22 |
| REFPOSITION | IVOA Reference Positions | OWL | Reference-position metadata of astronomical data | 9, 10, 38 | P3 | M1 — IVOA registry, 2019-03-15 |
| TIMESCALE | IVOA Time Scales | OWL | Astronomical measurement time scales; distinct from OWL-Time validity intervals | 9, 10, 38 | P3 | M1 — IVOA registry, 2019-03-15 |
| Not identified | Remaining portal entry (STY candidate, unconfirmed) | Unknown | Not assessed | — | Pending | MU |

Catalogue formats are reported display formats, not proof that all displayed terms are OWL classes. The table is a relevance assessment, not an assertion that any CQ is satisfied.

## Immediate reuse decisions to investigate

- **OBSF**: the IVOA source is dated 2026-06-09 and is explicitly unapproved. Its identifiers and aliases are candidates for reuse. The portal's indexed description also reports unvalidated LLM-generated mappings. Check identity, actual RDF typing, exact IRIs and source provenance before any equivalence or pilot dependency. Do not equate facility, organisation, site and platform by default.
- **OBSI**: inspect the source RDF and identify its instrument categories, individual identifiers, relations, and the precise namespace. Portal examples show both `https://ivoa.net/rdf/instrument#` and `https://www.ivoa.net/rdf/instrument#`; do not normalize or assert their equivalence without checking the source. The indexed submission date is 2026-06-05.
- **UAT / IVOA_UAT / MDL**: prefer referencing existing concepts for subject indexing, e.g. through `dcterms:subject`. Select a preferred UAT identifier policy and test mappings to the IVOA rendering before publishing. The IVOA UAT source describes itself as a republication using readable URIs and is dated 2026-01-02. Do not conflate concept, OWL class and physical individual.
- **IVOASEM**: check the actual vocabulary properties and their intended purpose before adopting any. This is vocabulary-management semantics, not an astronomy-wide domain ontology.

## OBSF distribution and stability clarification

The official IVOA description identifies OBSF as a vocabulary with preliminary terms and warns that identifiers may be removed without notice. The registry default is CC0 unless otherwise specified. The supplied OntoPortal-Astro v1.0 Turtle (`facilities_1.0(1).ttl`, SHA-256 `9f5f3ed6e3b3764684767719bd801057631fd3136f7f9ff026d0720df43c9840`) has no `dcterms:license` statements, no explicit `skos:Concept` typing, and fails strict Turtle parsing because `rdfs:` is undeclared. Adding that prefix in memory yields 72,144 triples and 2,370 literal-valued `owl:sameAs` statements. The user-provided WebVOWL screenshot of the canonical IVOA IRI reports 3,152 individuals under `skos:Concept` and CC0. These are different observations of distributions, not proof of graph equivalence. A direct RDF comparison remains outstanding. Do not extend the canonical licence to all additional portal content without checking its provenance and licence.

OBSI supplied Turtle (`merged_IVOA-2026-05-29_instruments.ttl`, SHA-256 `65e75fc3ec212dc4517037c734430ee0061fcb66079c81f6f8f609ae0b373ad9`) parses as 5,352 triples, with no explicit `skos:Concept` typing or `dcterms:license` statements and 97 literal-valued `owl:sameAs` statements. No global imports or class equivalences are approved for either resource. Original files were not modified.

For IVOA UCD, distinguish the published notation list from the draft RDF vocabulary (2025-04-01). The latter is M2 even if individual UCD notations are established. WMO resources fall outside this catalogue inventory and must undergo the same maturity and term-level checks independently.

## Implications for the lot 5B candidate

The four candidate OAKE classes (`ObservingNetwork`, `NetworkParticipation`, `RecognitionProgramme`, `RecognitionAward`) and eleven candidate object properties remain provisional. The catalogue-level screen does not establish the absence of equivalent terms. It suggests that facility and instrument identification, subject classification, and data product metadata should be reused rather than rebuilt. Actor relationships, source reconciliation, contextual network participation and historical recognition patterns still require a broader term-level search (including ORG, PROV-O, SOSA/SSN, OWL-Time and relevant certification vocabularies). No new class is approved by this report.

## Term-level review gate

For each candidate, record exact IRI, source version, licence, term kind, definition, constraints, maturity, applicable CQ, test fixture, and decision (reuse, specialize, map, defer, or justified new term). Record negative search results as scoped evidence rather than universal proof of absence. Use `owl:imports` only for intentional logical dependencies; a concept reference alone does not require importing its entire vocabulary. Use SKOS mappings for concept-to-concept links and OWL equivalence only where logical identity is established. Preserve source language and review status for translated external annotations.

The IVOA registry states that its vocabularies default to CC0 unless specified otherwise. This does not establish licences for all OntoPortal-Astro submissions or for independently sourced mappings. Exact licences, source versions and individual terms must be verified before redistributing external content.

## Sources

- OntoPortal-Astro catalogue: https://ontoportal-astro.eu/ontologies
- Indexed ASTRO catalogue: https://padc-ontoportal.obspm.fr/ontologies?categories=ASTRO
- IVOA vocabulary registry: https://www.ivoa.net/rdf/
- OBSF source: https://www.ivoa.net/rdf/obsfacility/2026-06-09/obsfacility.html
- OBSI portal: https://padc-ontoportal.obspm.fr/ontologies/OBSI?p=notes
- OBSI example term: https://padc-ontoportal.obspm.fr/ontologies/OBSI?p=widgets
- UAT: https://astrothesaurus.org/ and https://github.com/astrothesaurus/UAT
- IVOA UAT: https://www.ivoa.net/rdf/uat/2026-01-02/uat.html
- IVOA vocabulary recommendation: https://www.ivoa.net/documents/Vocabularies/20230206/REC-Vocabularies-2.1.html
- Development portal listing (STY candidate): https://voparis-ontoportal-dev.obspm.fr/recommender
- Local evidence: supplied OBSF and OBSI Turtle files; user screenshots of WebVOWL and OntoPortal-Astro submissions.
- Local OAKE source: `oake-main_202612111045.zip`, `docs/competency-questions.md`; `oake-lot5b-modelling-decisions.md`.
