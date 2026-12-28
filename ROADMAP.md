# OAKE Roadmap

**Current release** [v0.1.4](https://github.com/astrosemantics/oake/releases/tag/v0.1.4) · **Next target** v0.2.0 — Foundational semantic architecture and knowledge graph interoperability

The Ontology for the Astronomical Knowledge Ecosystem (OAKE) connects professional astronomy, amateur astronomy and citizen science. The first pilots use TESS-W photometers and Allsky cameras. The next step is to consolidate the shared semantic architecture against all 50 existing competency questions and demonstrate interoperability between independent knowledge graphs. Multilingual accessibility in all 11 supported languages and FAIRness and ontology engineering excellence are permanent requirements.

**Goal for 1.0.0** — A stable ontology with open decision-making and documented contributions from people involved in both amateur and professional astronomy.

[Semantic architecture in WIDOCO](https://astrosemantics.github.io/oake/assets/oake-semantic-architecture.svg) · [FAIR assessment history](FAIRNESS.md) · [OntoPortal-Astro](https://ontoportal-astro.eu/ontologies/OAKE)

The v0.2.0 release also targets two sourced all-sky installation graphs, an automated STARS4ALL TESS-W metadata graph and an integrated ecosystem monitoring portal.

## Release strategy

The table describes objectives for the ontology. Each knowledge graph can publish its own data releases independently. A new station or a corrected deployment date should normally require only a graph update.

| Version | Focus | Evidence of progress |
| --- | --- | --- |
| **0.1.0** · Published | Shared foundation | Lightweight OWL core, TESS-W and Allsky examples, a dark-sky recognition demonstrator and representative queries |
| **0.1.1** · Published | FAIRness and publication | Improved metadata, multilingual competency questions, automated checks and a version DOI |
| **0.1.2** · Published | FAIR consolidation | Enhanced metadata, semantic alignments, content negotiation and reproducible release checks |
| **0.1.3** · Published | FAIRness and Semantic Engineering Foundations | Automated FAIRness monitoring, assessment history, external registry checks, semantic disambiguation and multilingual discoverability |
| **0.1.4** · Published | Ontology quality and metadata consolidation | Single authoritative ontology source, OBO principles review, strengthened logical validation and machine-actionable discovery metadata |
| **0.2.0** | Foundational semantic architecture and knowledge graph interoperability | Coverage and reproducible validation of CQ1–CQ50, two sourced all-sky graphs, automated TESS-W metadata integration, an ecosystem dashboard portal, cross-graph interoperability, multilingual validation and a FAIR and engineering quality framework |
| **0.2.x** | STARS4ALL / TESS-W | Maintain and improve the automated station metadata graph, historical coverage and validation |
| **0.3.x** | Allsky | One graph designed for worldwide coverage, building on the v0.2.0 pilots and expanded as sources permit |
| **0.4.x** | Dark-sky designations | A time-aware territorial pilot linking certified areas to observing sites, subject to source availability and reuse rights |
| **0.5.x** | Federation | Extend the v0.2.0 interoperability demonstration into reproducible federation across independently versioned graphs, with evidence for each match |
| **0.6.x** | FRIPON and Global Meteor Network (GMN) | Compare station and camera metadata across meteor networks using a common deployment model |
| **0.7.x** | AAVSO and variable-star observing | Trace a documented contribution from an observer or programme to an observation and its data source |
| **0.8.x** | Professional networks and archives | Test the model on a professional observing network and demonstrate discovery of an archival data product |
| **0.9.x** | Release candidates | Run a public release review with amateur and professional contributors. Test compatibility and migration paths, and publish the decisions |
| **1.0.0** | Stable core and open governance | Publish the reviewed model, evidence of reuse, decision records and contributor credits across both astronomy communities |

The proposed sequence is indicative. Community feedback, access conditions and demonstrated needs may change the order. Mentioning a network does not imply participation or endorsement. Professional interoperability informs the design from the first pilots.

### v0.2.0 — Foundational semantic architecture and knowledge graph interoperability

This release establishes OAKE as a lightweight, generic, modular and reuse-first semantic glue for the astronomical knowledge ecosystem, rather than an exhaustive ontology of astronomy. It follows [VISION.md](VISION.md), [MODELLING_PRINCIPLES.md](MODELLING_PRINCIPLES.md) and [README.md](README.md). The software audit is one part of the wider conceptual audit, not a separate release objective.

| Strategic workstream | Tracking issue | Expected outcome |
| --- | --- | --- |
| Foundational architecture and interoperability | [#173](https://github.com/astrosemantics/oake/issues/173) | Documented semantic patterns and reproducible validation for CQ1–CQ50; cross-graph interoperability |
| Real-world Allsky and INDI-Allsky graphs | [#205](https://github.com/astrosemantics/oake/issues/205) | Two sourced, consent-aware installation descriptions and reusable patterns |
| Automated STARS4ALL integration | [#206](https://github.com/astrosemantics/oake/issues/206) | Reproducible API-to-RDF pipeline, validation and monitoring |
| Ecosystem dashboard portal | [#207](https://github.com/astrosemantics/oake/issues/207) | Five complementary monitoring areas, including connected graphs |
| Multilingualism | [#174](https://github.com/astrosemantics/oake/issues/174) | Coverage across all 11 supported languages, linguistic quality workflow and automated checks |
| FAIRness and ontology engineering excellence | [#175](https://github.com/astrosemantics/oake/issues/175) | Requirements catalogue, evidence-based baseline, quality assurance framework and release gates |

Operational work remains tracked in [#167](https://github.com/astrosemantics/oake/issues/167) and [#168](https://github.com/astrosemantics/oake/issues/168). FAIRness dashboard maintenance is tracked in [#170](https://github.com/astrosemantics/oake/issues/170); evaluator limitations are tracked in [#171](https://github.com/astrosemantics/oake/issues/171), currently associated with the 1.0.0 milestone.

Candidate pilot corpus (subject to evidence, reuse conditions and contributor agreement): Kersaint-Plabennec (Allsky), Chelmsford Skies (indi-allsky), GEVEX (AllSkEye), Pointe du Diable (ALPHEA), and STARS4ALL stars1523 (TESS-W). DarkSky International and ANPCEN provide recognition scenarios; FRIPON, professional observatories and space missions such as JWST provide additional architectural stress tests. Full graph population is not required for every domain. Unknown metadata must remain explicit.

- [ ] Inventory the v0.1.3 baseline, preserve v0.1.4 improvements and audit all 50 existing competency questions, preserving their identifiers (#173).
- [ ] Produce a coverage matrix, human-readable conceptual diagrams and documented semantic patterns for CQ1–CQ50.
- [ ] Evaluate existing semantic artefacts, including IVOA, UAT, WMO and generic Semantic Web standards; document reuse decisions and unresolved gaps (MP1, MP11, MP12).
- [ ] Address spatial, temporal, provenance and information qualification requirements across the model.
- [ ] Document source evidence, actors, organisations, sites and observing systems for the pilot corpus (#167; MP12–MP14).
- [ ] Compare identity, configuration, deployment, software, governance, observations, derived products, telemetry and public services (#168; MP7, MP15).
- [ ] Reconcile existing identifiers and patterns; introduce core or modular ontology changes only when demonstrated needs justify them (MP2–MP5, MP8–MP9).
- [ ] Validate all 50 questions with reference SPARQL queries, expected results and positive and negative test scenarios; use SHACL for appropriate data constraints. Distinguish missing source data from modelling gaps and verified records from illustrative test data (MP6, MP9, MP14).
- [ ] Demonstrate reproducible interoperability between independently identifiable graphs, preserving source identity, provenance and governance.
- [ ] Establish multilingual coverage and linguistic quality checks (#174).
- [ ] Establish the FAIR and ontology engineering quality framework and initial implementation (#175).
- [ ] Invite operator and contributor review; document feedback, limitations and release decisions.
- [ ] Run release quality gates and FAIRness checks; document outstanding external assessment limitations separately.

Automated harvesting of accessible and permitted TESS-W station metadata is a v0.2.0 objective, subject to API availability and reuse conditions. Worldwide Allsky harvesting, comprehensive inventories of other networks and operational federation at scale remain later objectives. A bounded cross-graph interoperability demonstration remains required. Release readiness depends on evidence rather than a fixed deadline.

### Operational deliverables for v0.2.0

- [ ] Publish two sourced Allsky and INDI-Allsky installation graphs (#205), subject to operator consent and privacy requirements. Distinguish persistent identity, configuration, deployment, operational status, maintenance, observation capabilities and service availability.
- [ ] Assess STARS4ALL API access, metadata coverage, identifiers and reuse conditions (#206). Generate RDF for all accessible and permitted TESS-W station records with stable identities, provenance, scheduled synchronisation and validation. Preserve the last valid graph on failed or incomplete updates.
- [ ] Develop the GitHub Pages ecosystem portal (#207) with five monitoring areas: ontology and releases, FAIRness, external registries and discoverability, knowledge graphs, and semantic quality.
- [ ] Register the STARS4ALL and all-sky graphs with machine-readable metadata, source and governance information, compatible OAKE versions, validation results and access links. For automated graphs, expose synchronisation status, last successful update, counts and completeness indicators.
- [ ] Reuse existing monitoring workflows and separate collection, indicator generation and presentation. Preserve persistent URLs, WIDOCO access and v0.1.4 discovery metadata; support all 11 languages and right-to-left rendering.
- [ ] Coordinate discoverability (#178) and multilingual abstracts (#199) with the portal and release quality requirements.

### Architecture and scope

- **Shared ontology (TBox).** Reuse SOSA/SSN, PROV-O, ORG, OWL-Time and SKOS. Check astronomy-specific resources such as IVOA vocabularies and the Unified Astronomy Thesaurus (UAT), and WMO resources where relevant.
- **Optional extensions.** Use SKOS for controlled terms, SHACL for validation and an optional OWL module when a demonstrated modelling gap requires additional semantics.
- **Independent knowledge graphs (ABoxes).** Each maintainer controls identifiers, provenance, licences, access, versioning and updates. Graphs declare which OAKE version they use. A shared need demonstrated by multiple applications is a candidate for the core.

### Permanent cross-cutting quality requirements

These requirements apply to v0.2.0 and every subsequent release, including beyond 1.0.0.

#### Multilingual accessibility (#174)

- [ ] Maintain required labels, definitions, controlled vocabulary annotations and competency questions in all 11 supported languages, with stable language-independent identifiers.
- [ ] Define coverage requirements for generated and manually maintained documentation; verify WIDOCO outputs, language tags, non-Latin scripts and right-to-left rendering where applicable.
- [ ] Establish terminology consistency, translation provenance, community review and correction workflows. Measure completeness separately from linguistic accuracy and human review status.
- [ ] Establish a versioned coverage baseline and automated multilingual regression checks.

#### FAIRness and ontology engineering excellence (#175)

- [ ] Catalogue applicable FAIR recommendations for semantic artefacts and ontology engineering best practices, including requirements not assessed by FOOPS! or O'FAIRe.
- [ ] Establish an evidence-based baseline and assessment matrix with automated, manual and hybrid checks, documented applicability, limitations and versioned results.
- [ ] Review persistent identifiers, metadata, licensing, accessibility, semantic reuse, dependencies, logical consistency, validation, versioning, provenance, governance, reproducibility and sustainability.
- [ ] Maintain automated FAIR assessments and investigate evaluator discrepancies without optimising scores at the expense of semantic correctness.
- [ ] Establish a prioritised improvement process and publish outstanding gaps. Comprehensive assessment and initial implementation are required for v0.2.0; full compliance with every applicable recommendation is a continuing objective.

#### Release quality gates

- [ ] Verify semantic and logical quality, competency question coverage and cross-graph interoperability.
- [ ] Verify multilingual completeness, consistency checks and documented linguistic review status.
- [ ] Verify FAIR and engineering requirements, persistent identifiers, distributions, documentation and reproducibility.
- [ ] Verify compatibility and regression tests; document justified exceptions, unresolved limitations and release decisions.

### What makes OAKE ready for 1.0.0?

#### Open governance and participation

- [ ] **Open decisions.** Publish how people can propose changes, join reviews, take on responsibilities and resolve disagreements. Document who decides and how contributors can request reconsideration.
- [ ] **Contributions beyond the founder.** Document substantive contributions from multiple people beyond the founding maintainer, including participants from amateur astronomy clubs or networks and from professional observatories, research organisations or networks. Link each contribution to a public record of its outcome.
- [ ] **Shared responsibility.** Demonstrate that contributors beyond the founder have taken part in reviewing and deciding a substantive change to the shared model. Publish the rationale, including how differing views were handled.

#### Technical and scientific readiness

- [ ] Demonstrate a documented use case spanning professional and amateur astronomy or citizen science, with evidence from independently maintained sources.
- [ ] Rebuild representative graphs from permitted inputs and run the published SHACL checks and SPARQL queries against versioned test data.
- [ ] Trace each reported result to its source, applicable time interval and reuse conditions. Explain missing or uncertain matches.
- [ ] Review stable identifiers, term definitions, supported alignments, deprecation rules and migration examples with users of the model.
- [ ] Verify multilingual documentation, RDF distributions, persistent links, citation metadata and release reproducibility. Publish the review findings and outstanding limitations.

Readiness depends on evidence of reuse and stability. Worldwide coverage and participation by every named network remain longer-term ambitions.

## Cross-cutting priority — astronomical actors and semantic federation

For each pilot, identify existing descriptions of organisations, people, communities, networks and programmes. Reuse authoritative identifiers and descriptions, transform resources where permitted and document unresolved identities.

- [ ] Inventory directories, datasets, ontologies and knowledge graphs across amateur, participatory and professional astronomy.
- [ ] Assess the AFA directory, NASA Night Sky Network, IAU pro-am initiatives, Wikidata, ROR, ORCID and IVOA registries for coverage, licensing, identifiers and update mechanisms.
- [ ] Evaluate ORG, FOAF and PROV-O for affiliations, roles and collaborations. Record their temporal validity and protect private information.
- [ ] Demonstrate actor and organisation links across selected TESS-W and Allsky entities, with reproducible mappings and representative queries.
- [ ] Review existing federation services and document which discovery needs remain unmet.

## Legend

- [x] Completed
- [ ] Remaining work
- [ ] In progress
- 💡 Long-term vision

Completion marks reflect the confirmed project milestones. Unchecked items include planned or ongoing work and any milestones whose completion still needs to be confirmed.

---

## Repository

- [x] Create the GitHub repository
- [x] Design the OAKE visual identity
- [x] Publish the README
- [x] Add the project licence (CC BY 4.0)
- [x] Add citation metadata (CITATION.cff)
- [x] Create the first GitHub release
- [x] Enable GitHub–Zenodo integration
- [ ] Check that future Zenodo records resolve to the intended release and DOI

---

## Documentation

- [x] Initial project description
- [x] Project roadmap
- [ ] Vision Paper
- [x] Vision document
- [x] Governance model
- [x] Contributing guidelines
- [x] Usage and reuse guidelines
- [x] Release changelog
- [x] FAIRness assessment and improvement documentation
- [ ] Code of conduct
- [ ] Frequently Asked Questions (FAQ)
- [x] Document the separation between the shared ontology, optional extensions and knowledge graphs
- [ ] Document the intended use cases and the rationale behind modelling decisions

---

## Value and use cases

OAKE should be driven not only by what can be modelled, but by what semantic interoperability makes possible for astronomy communities.

Its development should demonstrate concrete benefits for amateur astronomy, professional astronomy, citizen science and the organisations and infrastructures connecting them.

Particular attention will be given to use cases that cross traditional community or domain boundaries and cannot be addressed effectively by isolated datasets or models.

- [ ] Identify concrete information needs from amateur astronomy
- [ ] Identify concrete information needs from professional astronomy
- [ ] Identify shared needs involving citizen science, education, outreach and dark-sky initiatives
- [ ] Identify cross-community scenarios connecting amateur and professional astronomy
- [x] Translate representative information needs into competency questions
- [ ] Identify which questions can already be answered using existing semantic resources
- [ ] Identify which questions require semantic connections currently missing between resources
- [ ] Demonstrate the added value of OAKE through representative knowledge graphs and queries
- [ ] Use demonstrated benefits and unresolved questions to prioritise further modelling work

---

## Conceptual model

- [ ] Define the scope
- [ ] Identify stakeholders, astronomy communities and knowledge domains
- [ ] Examine how major professional astronomy domains are structured and represented in existing semantic resources
- [ ] Define the core concepts and their relationships
- [ ] Consolidate competency questions derived from demonstrated community needs
- [ ] Identify competency questions that cross amateur, professional and citizen-science contexts
- [ ] Distinguish organisations, projects, networks, observing facilities, geographical sites, platforms, instruments and deployments
- [ ] Distinguish individual instruments from instrument types and models
- [ ] Address both observation networks and territorial astronomy ecosystems
- [ ] Produce human-readable conceptual diagrams showing actors, organisations, projects, programmes, missions, networks, activities, resources and knowledge, with spatial, temporal, provenance and qualification dimensions
- [ ] Validate the conceptual architecture against all 50 existing competency questions
- [ ] Refine the model through representative examples, knowledge graphs and community feedback

---

## Semantic interoperability

- [ ] Review existing astronomy knowledge-graph and semantic-integration initiatives, starting with [Helio-KNOW](https://github.com/rmcgranaghan/Helio-KNOW/)
- [ ] Investigate comparable initiatives across heliophysics, planetary science and other astronomy domains
- [ ] Review existing ontologies and controlled vocabularies
- [ ] Prioritise reuse before introducing OAKE-specific terms
- [ ] Evaluate reuse and alignments involving SOSA/SSN, SAREF and SAREF4ENVI
- [x] Review [issue #10](https://github.com/astrosemantics/oake/issues/10), migrate the deprecated SSN terms and document the [SOSA/SSN namespace policy](docs/semantic-alignments.md)
- [ ] Evaluate reuse and alignments involving SKOS, PROV-O, ORG, GeoSPARQL, OWL-Time, DCAT and Schema.org
- [ ] Review astronomy-specific resources, including relevant IVOA vocabularies and the Unified Astronomy Thesaurus (UAT)
- [ ] Review relevant WMO semantic resources and standards for atmospheric and environmental phenomena
- [ ] Review citizen science resources, including PPSR Core and the Citizen Science Ontology (CSO)
- [ ] Document vocabulary versions, mapping rationale, limitations and unresolved gaps
- [ ] Validate proposed alignments against the competency questions and practical use cases

The resources listed here are candidates for evaluation, not commitments to import every vocabulary or declare equivalence between their terms.

---

## Core ontology

- [ ] Document and stabilise the registered W3ID namespace and identifier policy
- [x] Define ontology metadata
- [ ] Formalise the shared model using existing classes and properties wherever appropriate
- [ ] Define additional OAKE classes, object properties and datatype properties only where justified by identified gaps
- [ ] Maintain a clear separation between ontology schema and instance data
- [x] Provide representative RDF examples
- [x] Define SHACL validation shapes where useful
- [ ] Test the model with competency questions and example queries
- [x] Publish the initial OAKE v0.1.0 release with documentation
- [ ] Verify RDF distributions as release assets for each new version

---

## FAIRness and publication

The O'FAIRe score displayed by OntoPortal-Astro has increased across the first three releases:

| Version | O'FAIRe score | Change |
| --- | ---: | ---: |
| v0.1.0 | 282.39 | — |
| v0.1.1 | 327.39 | +45.00 |
| v0.1.2 | 342.25 | +14.86 |

This represents a 21.2% increase in raw score since v0.1.0. Differences in assessment methodology and maximum credits must be considered when comparing results.

Automated monitoring now retrieves assessment scores and maximum credits directly from OntoPortal-Astro and compares them with the official O'FAIRe configuration.

Discrepancies between observed and reference maximum scores are explicitly reported rather than silently corrected. Assessment results are associated with the evaluated ontology version, independently of the latest published or indexed version.

### Published baseline

- [x] Establish the initial assessment, enrich FAIR metadata and document vocabulary reuse.
- [x] Translate 50 competency questions into 11 languages and automate coverage checks.
- [x] Archive [v0.1.1](https://doi.org/10.5281/zenodo.25158234) and distinguish its DOI from the [concept DOI](https://doi.org/10.5281/zenodo.25158233).
- [x] Record the v0.1.1 assessment on OntoPortal-Astro.

### v0.1.2 checklist

- [ ] Compare O'FAIRe, FOOPS! and SchemaScope findings by version and assessment date in [FAIRNESS.md](FAIRNESS.md). Record the input assessed and any unsupported criteria.
- [ ] Test persistent W3ID identifiers, HTTP content negotiation and alternative format links separately. Verify that distributions describe the same RDF graph.
- [ ] Review provenance, licence, access rights and vocabulary reuse. Add imports or equivalence axioms only when the semantics justify them.
- [ ] Verify public catalogue records and identifiers for LOV, FAIRsharing, BARTOC and Bioregistry. Track pending requests separately from confirmed registrations.
- [ ] Run publication checks in preview mode. Check version consistency, release notes, distribution assets and citation metadata.
- [ ] After publication, verify the release DOI, documentation and archived files. Record the new assessment once the portal identifies v0.1.2.

Repeat the relevant checks for each subsequent release. Record external delays separately so that maintainers can distinguish them from regressions in OAKE.

### v0.1.3 — Continuous FAIRness Monitoring

Establish a continuous, automated and version-aware FAIRness
monitoring framework, retrieving assessment results directly
from external ontology registries and evaluation services.

The objective is to minimise manual reporting, improve
assessment reproducibility and establish FAIRness monitoring
as a sustainable component of the ontology lifecycle.

Tracked in [issue #142](https://github.com/astrosemantics/oake/issues/142).

- [x] Implement a configurable external ontology registry monitoring framework.
- [x] Automate LOV and OntoPortal-Astro monitoring through GitHub Actions.
- [x] Detect discrepancies between published, indexed and evaluated ontology versions.
- [x] Retrieve O'FAIRe assessment results directly from OntoPortal-Astro.
- [x] Extract individual scores for all 61 assessment questions and 15 criteria.
- [x] Dynamically extract assessable (MAX1) and theoretical (MAX2) maximum scores.
- [x] Calculate scores and percentages for each FAIR principle and the global assessment.
- [x] Implement internal score-bound consistency checks.
- [x] Retrieve the official O'FAIRe scoring reference from a version-pinned source.
- [x] Detect discrepancies between observed and reference maximum scores.
- [x] Generate structured JSON and human-readable TXT monitoring reports.
- [x] Publish and validate monitoring reports as GitHub Actions artifacts.
- [x] Validate assessment completeness, score consistency and evaluated-version identification.
- [x] Strengthen HTTP error handling, retry behaviour and isolation of external service failures.
- [x] Define a JSON Schema for monitoring reports and validate reports automatically.
- [x] Record execution provenance, retrieval timestamps, service availability and check summaries.
- [x] Extend monitoring to Zenodo, W3ID, FAIRsharing and Bioregistry, distinguishing pending registrations from confirmed records.
- [x] Implement FOOPS! and SchemaScope monitoring adapters with automated tests.
- [ ] Enable FOOPS! monitoring once API usage conditions have been clarified.
- [ ] Enable SchemaScope monitoring once OAKE registration and live integration have been verified.
- [ ] Integrate BARTOC once a suitable accessible interface has been verified.
- [x] Integrate 124 automated registry monitoring tests into GitHub Actions.
- [x] Verify compatibility with the general OAKE quality checks (223 successful tests and one skipped tag-dependent test).
- [x] Isolate citation validation dependencies and validate the release preparation workflow in preview mode.
- [ ] Confirm scheduled and manual monitoring on the default branch after integration of [PR #145](https://github.com/astrosemantics/oake/pull/145).
- [x] Establish persistent assessment history across ontology versions.
- [ ] Generate structured CSV assessment reports.
- [x] Develop an automated FAIRness dashboard with historical comparisons.
- [ ] Detect persistent synchronisation discrepancies and FAIRness regressions.
- [ ] Support automated registry updates where documented interfaces permit them.
- [x] Complete documentation of assessment provenance, retrieval dates and methodological limitations.
- [ ] Ensure the monitoring framework can be reused by other ontology projects.
- [x] Declare ontology maturity status and enforce metadata validation (#143).
- [x] Implement multilingual semantic disambiguation and discoverability improvements (#144).
- [x] Automate O'FAIRe and FOOPS! assessment history and dashboard generation (#147).
- [x] Correct duplicated WIDOCO architecture illustrations across all supported languages (#151).
- [x] Generate multilingual SEO metadata and an XML sitemap.
- [ ] Validate published structured metadata and monitor search engine indexing.

The monitoring framework, persistent assessment history, automated FAIRness dashboard and multilingual discoverability mechanisms have been implemented and validated. Manual execution of external registry monitoring on the default branch has been confirmed.

Scheduled execution, additional registry integrations, persistent discrepancy alerts, automated registry updates and search engine indexing remain follow-up activities.

The monitoring framework must distinguish ontology quality issues from external indexing delays, assessment limitations and changes in evaluation methodologies.

---

## Knowledge graph development

The initial examples test modelling choices. Each new sourced graph should document the difference between illustrative data and verified records. Start with metadata and links to services or datasets. Ingesting image archives or continuous observation streams is outside the initial scope.

### 0.2.0 and 0.2.x — STARS4ALL / TESS-W

- [x] Initiate discussions with the STARS4ALL team.
- [ ] For 0.2.0, use stars1523 to document a first real deployment with source evidence, a station, a photometer, a responsible actor where public, and a data access point where available.
- [ ] Verify API access, permitted metadata reuse and maintenance responsibilities before extending coverage (#206).
- [ ] Test replacement and relocation of instruments, including incomplete dates. Publish SHACL checks and a query identifying the instrument deployed at a site on a given date.
- [ ] Automate the transformation for all accessible and permitted station records in v0.2.0; validate, publish and monitor the derived graph independently of the ontology. Continue improving coverage and historical information in 0.2.x.

### 0.2.0 pilots and 0.3.x — Allsky

- [x] Open a [community discussion](https://github.com/AllskyTeam/allsky/discussions/5828).
- [ ] Publish the two sourced installation graphs in v0.2.0 (#205), subject to consent; document maintenance and failures without inferring equipment status from missing images.
- [ ] Design one worldwide Allsky graph for 0.3.x. Build on the v0.2.0 pilots, including Kersaint-Plabennec and, subject to the contributor's agreement, Chelmsford Skies.
- [ ] Assess the camera map and other sources for stable identifiers, update mechanisms, reuse rights and location privacy.
- [ ] Separate station identity, camera and lens, host computer, software, deployment history and public services. Distinguish an unavailable image from a confirmed equipment outage.
- [ ] Validate a minimal public record and richer contributor-supplied descriptions with the same model. Document coverage gaps before scaling up.

### 0.4.x — Dark-sky designations

- [x] Contact DarkSky International about existing resources and possible vocabulary governance.
- [ ] Review feedback before deciding whether to reuse an existing vocabulary or create a dedicated SKOS scheme or OWL module. Publication and governance arrangements remain open.
- [ ] Compare official sources for DarkSky International, DarkSky France and ANPCEN. Keep programme identities and awarding organisations distinct.
- [ ] Separate the territory, responsible organisations, designation, historical tier and status. Retain the source and effective dates of each documented change.
- [ ] Test successive boundaries using Alpes Azur Mercantour. Link each reserve extent to its documented core and peripheral areas. Check geometry and date coverage before asserting spatial membership.

### 0.5.x — Federation

Build on the bounded cross-graph interoperability demonstration required for v0.2.0; extend towards operational federation without requiring centralisation.

- [ ] Ask which photometers and all-sky cameras operated inside a certified reserve during a given period. Test with versioned graph snapshots and report unresolved cases.
- [ ] Compare results with those available from each source alone. Publish the query, input versions and expected results.
- [ ] Test a station replacement and a boundary change to detect false historical matches.

### 0.6.x — Meteor networks

- [ ] Explore [FRIPON](https://www.fripon.org/) and [Global Meteor Network](https://globalmeteornetwork.org/) as separate candidate sources. Compare station identifiers, camera deployments, participating organisations and services.
- [ ] Test which stations could have observed the same event, given time and coverage evidence. Require independent evidence before linking detections to a single event.

### 0.7.x — Variable stars

- [ ] Assess [AAVSO](https://www.aavso.org/) resources for permitted links between observing programmes, contributors, targets, photometric observations and datasets.
- [ ] Test discovery of observations of one target across programmes. Preserve source identifiers, attribution and access conditions.

### 0.8.x — Professional networks and archives

| Candidate | Question to test |
| --- | --- |
| [Las Cumbres Observatory](https://lco.global/observatory/) | Which telescope, instrument and site supported a given robotic observation? |
| [Global Oscillation Network Group (GONG)](https://nso.edu/telescopes/nisp/gong/) | Which sites contributed solar observations during a specified interval, and what gaps remain? |
| [ESO Science Archive](https://www.eso.org/public/science/archive/) | Can a user follow a link from an instrument and observing programme to an archived data product and its access conditions? |

- [ ] Select a network and an archive based on accessible metadata and reuse conditions. Test each independently before attempting cross-source links.
- [ ] Evaluate IVOA identifiers, Registry records, ObsCore and UAT terms. Document mappings, unsupported fields and ambiguous matches.
- [ ] Compare the professional deployment model against the TESS-W and Allsky pilots. Publish a query showing which relationships can be reused across communities.

### Astronomy in Brittany — territorial knowledge graph

This regional use case can test links across network graphs as data become available.

- [ ] Use the collaborative uMap of astronomy in Brittany as an initial data source
- [ ] Review, structure and map its metadata to OAKE
- [ ] Describe the regional ecosystem: organisations, networks, observatories, instruments, services, knowledge resources, citizen science initiatives and astronomical events
- [ ] Include people and their roles where relevant, with appropriate consent and privacy safeguards
- [ ] Represent relationships between actors, places, equipment and activities
- [ ] Link regional entities to the international network graphs where relevant
- [ ] Establish a contribution and update process that preserves source provenance

### Shared requirements across knowledge graphs

- [ ] Define persistent identifiers and entity reconciliation practices
- [ ] Preserve source attribution, licensing and provenance
- [ ] Document coverage, uncertainty and missing information
- [ ] Define validation rules and reproducible metadata transformation workflows
- [ ] Maintain each graph's ownership and update responsibilities independently
- [ ] Support links between graphs without requiring their consolidation into one dataset
- [ ] Provide example queries demonstrating concrete benefits for different astronomy communities
- [ ] Demonstrate queries spanning multiple independently maintained knowledge graphs
- [ ] Demonstrate cross-community queries connecting amateur and professional astronomy
- [ ] Evaluate which questions become answerable only when previously separate ecosystem components are semantically connected

---

## Building open governance

The [governance document](GOVERNANCE.md) describes the current single-maintainer model. The steps below describe how OAKE aims to share responsibility by 1.0.0. The [contribution guide](CONTRIBUTING.md) is the starting point for anyone who wants to participate.

| Stage | Action | Public evidence |
| --- | --- | --- |
| 0.2.x–0.4.x | Invite station operators, clubs, network teams and domain specialists to check pilot descriptions and propose corrections. Accept written feedback outside GitHub. | Issues or agreed summaries linking feedback to a corrected example, competency question or modelling decision |
| 0.5.x–0.8.x | Invite contributors from amateur and professional organisations to review the same cross-network use case. Agree on review and decision roles and update the governance document. | Named responsibilities, with consent, and a joint review of a proposed change |
| 0.9.x | Apply the published process to the release candidate. Invite public comments and explain which proposals were accepted, deferred or declined. | Release review, contributor credits, decision log and outstanding concerns |

Scientific review, corrected metadata, translations, documentation, tests and code all count when their outcome is documented. An invitation alone does not count as a contribution. Ask permission before publishing personal details or correspondence. Record an organisation as a formal participant only when it has confirmed that role.

## Community and dissemination

- [ ] Engage potential contributors around the conceptual model and use cases
- [ ] Discuss proposed applications with the relevant network teams before treating them as collaborative deliverables
- [x] Publish OAKE on OntoPortal-Astro
- [x] Publish v0.1.1 on Zenodo
- [ ] Create the project website
- [ ] Present OAKE at conferences
- [ ] Build an international community
- [ ] Establish a feedback process from knowledge graph maintainers to the shared ontology

---

## Future integration and collaboration opportunities

The following candidates illustrate the intended breadth of OAKE. Participation, timing and data access remain open. Assess each candidate against existing semantic resources, concrete use cases, reuse conditions and community interest.

| Domain | Candidate initiatives | Potential connections |
| --- | --- | --- |
| Variable stars | [AAVSO](https://www.aavso.org/) | Observers, observing programmes, research collaborations |
| Exoplanets | [ExoClock](https://www.exoclock.space/), [Exoplanet Watch](https://exoplanets.nasa.gov/exoplanet-watch/) | Transit observations, amateur contributors, professional missions |
| Meteors | [Global Meteor Network](https://globalmeteornetwork.org/) | Stations, cameras, complementary networks including FRIPON |
| Dark skies | [Globe at Night](https://globeatnight.org/) | Citizen science, sites, light pollution, complementary TESS-W activities |
| Occultations | [IOTA](https://occultations.org/) | Observers, campaigns and scientific collaborations |
| Radio astronomy | [Radio JOVE](https://radiojove.gsfc.nasa.gov/) | Participatory radio observations, instruments and education |
| Lunar and planetary astronomy | [ALPO](https://alpo-astronomy.org/), [BAA](https://britastro.org/) | Associations, observing sections and scientific programmes |
| Participatory observing | Unistellar science programmes | Distributed instruments and research collaborations |
| Comets | Sungrazer Project | Citizen scientists, space-based observations and discoveries |

Communities may propose further use cases. ExoClock could complement the variable-star pilot by testing how observing campaigns link to professional missions.

---

## Potential future thematic extensions

💡 Candidate areas to be explored through demonstrated requirements and existing semantic resources:

- Citizen science and participatory astronomy
- Extended dark-sky protection and light-pollution coverage beyond the initial recognition demonstrator
- Astronomical education and outreach
- Space missions
- Planetariums
- Astronomical heritage
- Other specialised requirements identified through community knowledge graphs

These areas do not automatically require separate ontology modules. Amateur and professional astronomy are considered interconnected parts of the same astronomical knowledge ecosystem rather than separate modelling silos. Extensions will be introduced only when their scope and added value are demonstrated and existing semantic resources leave a documented gap.

---

## Long-term vision

💡 Develop OAKE as a modular semantic ecosystem that enables interoperability across worldwide astronomy by connecting people, organisations, infrastructures, instruments, observations, services and knowledge resources through shared semantic standards.

OAKE should enable questions and applications that are difficult to address when these resources remain semantically isolated, including use cases spanning amateur astronomy, professional astronomy, citizen science and other parts of the astronomical ecosystem.

This vision combines interoperable, independently maintained knowledge graphs at international, network and territorial scales, supported by a shared and progressively refined semantic model. OAKE acts as semantic glue, preserving the autonomy of specialised graphs and connecting them through reusable semantic patterns. Multilingual accessibility and evidence-based FAIR and ontology engineering excellence remain permanent commitments.
