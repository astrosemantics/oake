# OAKE Roadmap

This roadmap tracks the progressive development of the Ontology for the Astronomical Knowledge Ecosystem (OAKE).

The project follows an incremental, reuse-first approach. Each milestone is intended to produce reusable semantic artefacts that benefit both the astronomy community and the broader Semantic Web ecosystem.

OAKE is intended to provide a shared semantic foundation for multiple knowledge graphs, rather than a single centralised dataset. Its development distinguishes three complementary layers:

- **Shared ontology:** reusable concepts, relationships and alignments describing the astronomical knowledge ecosystem.
- **Optional extensions:** domain- or network-specific requirements that cannot be adequately addressed through the shared model and existing vocabularies.
- **Knowledge graphs:** independently maintained data using OAKE, with their own sources, provenance, governance and update processes.

The ontology schema and knowledge graph instances will be maintained separately. Feedback from practical applications will inform the evolution of the shared model.

## Release strategy

**Current status:** initial public release (v0.1.0); v0.1.1 is in preparation, focusing on FAIRness, documentation and reproducible publication.

Each minor release should have one primary objective. Later milestones are indicative, not commitments or delivery dates. Community feedback may change their order or scope.

| Release | Primary objective | Expected outcome | Contributions sought |
| --- | --- | --- | --- |
| **0.1.0 — initial foundation** | Connect astronomical actors and demonstrate the shared model with TESS-W and Allsky | Minimal ontology, documented mappings, two network pilot graphs, a minimal dark-sky recognition demonstrator and representative queries | Network maintainers, amateur and professional astronomers, semantic modelling reviewers |
| **0.1.1 — FAIRness and publication foundations** | Consolidate the initial foundation without changing the core conceptual model | Improved FAIR metadata, multilingual competency questions, documentation, automated checks, versioned distributions and first Zenodo archival | Feedback, issue reports and review |
| **0.1.x — consolidation** | Continue stabilising the initial foundation and develop practical network use cases | Metadata and alignment improvements, community discussions and reproducible knowledge graph workflows | Network maintainers, data providers and semantic modelling reviewers |
| **0.2.0 — FRIPON** | Test extensibility with a third observation network | FRIPON pilot reusing the shared model; documented gaps | FRIPON community and meteor observation specialists |
| **0.3.0 — actors and collaborations** | Enrich the initial actor model and its relationships | Broader representation of affiliations, roles and collaborations; potential territorial pilot | Associations, federations, laboratories and directory maintainers |
| **0.4.0 — professional interoperability** | Strengthen connections with professional astronomy infrastructures | Demonstrated cross-community links and queries using relevant existing standards | Professional infrastructures, IVOA and semantic resource maintainers |

Cross-community interoperability and reuse of professional resources are guiding principles from 0.1.0, not work deferred entirely to 0.4.0. No external participation is assumed.

## Initial dark-sky recognition demonstrator

- [ ] Assess official sources for DarkSky International, DarkSky France and ANPCEN, including their documented relationships and distinct recognition programmes.
- [ ] Define a minimal recognition-type vocabulary and represent programme creation dates, awarding events, validity and changes with source evidence.
- [ ] Demonstrate a sourced recognition record and its connection to a territory; test instrument discovery where spatial and temporal evidence permits.
- [ ] Preserve historical records and distinguish source updates from real-world changes.

Comprehensive territorial inventories, geometries and historical backfills are deferred.

## Foundational priority — astronomical actors and semantic federation

Before expanding the instrument and observation model, identify existing descriptions of organisations, people, communities, networks, programmes and their relationships. Reuse authoritative identifiers and descriptions, transform non-semantic resources where permitted, and fill only demonstrated gaps.

- [ ] Inventory existing directories, registries, ontologies and knowledge graphs, with particular attention to amateur and participatory astronomy and their links to professional research
- [ ] Assess candidate sources such as the AFA directory, NASA Night Sky Network, IAU pro-am initiatives, Wikidata, ROR, ORCID and IVOA registries; verify coverage, access, licensing, identifiers and update mechanisms
- [ ] Document existing semantic coverage and gaps; distinguish directories, structured datasets and RDF knowledge graphs
- [ ] Evaluate reuse of ORG, FOAF, PROV-O and other relevant vocabularies for the minimal actor model
- [ ] Define source attribution, identity reconciliation, temporal validity and privacy requirements
- [ ] Demonstrate the actor model with selected TESS-W and Allsky entities, without attempting a worldwide census
- [ ] Document reproducible mappings and transformations and demonstrate cross-source discovery through representative queries

The existence or absence of a comparable global semantic federation remains a question for the state-of-the-art review. The initial release does not require a production federation service or exhaustive coverage.

## Legend

- [x] Completed
- [ ] Remaining work
- [ ] 🚧 In progress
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
- [ ] Archive the first release on Zenodo and obtain DOI identifiers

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
- [ ] Produce the conceptual diagram
- [ ] Refine the model through representative examples, knowledge graphs and community feedback

---

## Semantic interoperability

- [ ] Review existing astronomy knowledge-graph and semantic-integration initiatives, starting with [Helio-KNOW](https://github.com/rmcgranaghan/Helio-KNOW/)
- [ ] Investigate comparable initiatives across heliophysics, planetary science and other astronomy domains
- [ ] Review existing ontologies and controlled vocabularies
- [ ] Prioritise reuse before introducing OAKE-specific terms
- [ ] Evaluate reuse and alignments involving SOSA/SSN, SAREF and SAREF4ENVI
- [ ] Review GitHub issue #10 and correct SOSA/SSN term namespaces in the draft examples according to the applicable specification; document the selected vocabulary version
- [ ] Evaluate reuse and alignments involving SKOS, PROV-O, ORG, GeoSPARQL, OWL-Time, DCAT and Schema.org
- [ ] Review astronomy-specific resources, including relevant IVOA vocabularies and the Unified Astronomy Thesaurus (UAT)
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
- [ ] Verify and publish versioned RDF distributions as release assets

---

## FAIRness and publication

FAIRness is a continuous improvement objective. See [FAIRNESS.md](FAIRNESS.md) for the assessment history, criteria and priorities. The initial O'FAIRe assessment of v0.1.0 yielded 282.39 points (59% as displayed by OntoPortal-Astro). The target is to improve FAIRness without introducing unjustified imports, mappings or metadata.

- [x] Establish the initial O'FAIRe baseline and improvement roadmap
- [x] Enrich FAIR metadata and document vocabulary reuse
- [x] Translate the 50 competency questions into all 11 supported languages
- [x] Add automated multilingual coverage checks
- [ ] Complete version harmonisation and final release validation
- [ ] Verify persistent W3ID version identifiers
- [ ] Publish versioned RDF distributions and archive the release on Zenodo
- [ ] Integrate DOI information into citation and RDF metadata with appropriate version scope
- [ ] Submit the updated ontology to OntoPortal-Astro and record the new O'FAIRe assessment
- [ ] Explore additional relevant ontology catalogues

---

## Knowledge graph development

OAKE will be tested through complementary real-world knowledge graph use cases. Each application explores different parts and relationships of the astronomical knowledge ecosystem. TESS-W and Allsky are the initial release priorities; FRIPON is the next proposed network integration.

The initial use cases are TESS-W / STARS4ALL and Allsky, complemented by a dark-sky recognition demonstrator. The immediate priority is to engage the Allsky and STARS4ALL maintainers, explore sustainable metadata harvesting and independently maintained knowledge graphs, and then engage relevant dark-sky communities. FRIPON and the territorial astronomy ecosystem in Brittany remain subsequent candidates. Additional knowledge graphs should progressively be contributed by other communities and projects.

These are proposed applications, not established partnerships or commitments by the networks concerned. Their purpose is both to demonstrate useful applications of OAKE and to expose requirements that can improve the shared semantic model. Ingestion of observation streams or image archives is not assumed as an initial requirement.

### 1. TESS-W / STARS4ALL — international photometer network

Initial pilot available — broader knowledge graph development planned

- [ ] Initiate discussions with the STARS4ALL teams about a dedicated knowledge graph for the international TESS-W network
- [ ] Jointly clarify needs, scope, available metadata, reuse conditions and possible maintenance arrangements
- [ ] Map relevant instruments, sites, deployments, actors and services to OAKE
- [ ] Develop and review a pilot before considering broader international coverage
- [ ] Feed reusable modelling requirements back into OAKE

### 2. Allsky — Thomas Jacquin / Allsky community

Initial pilot available — broader knowledge graph development planned

- [ ] Explore a dedicated knowledge graph for the international Allsky camera network
- [ ] Discuss the approach with the relevant maintainers and contributors
- [ ] Assess metadata available through the camera map and other documented sources
- [ ] Describe camera installations, camera–lens configurations, sites, contributors and accessible services
- [ ] Reuse the shared model and identify requirements not covered by the TESS-W use case
- [ ] Define provenance, validation and update processes

### 3. FRIPON — meteor detection network

⏳ Proposed — v0.2.0

- [ ] Explore the relevance of an OAKE-based knowledge graph with the FRIPON teams
- [ ] Identify accessible metadata, reuse conditions and network-specific requirements
- [ ] Describe stations, instruments, sites, participating organisations and services
- [ ] Evaluate which patterns can be shared with TESS-W and Allsky and which require additional modelling

### 4. Astronomy in Brittany — territorial knowledge graph

⏳ Proposed — v0.3.0 or later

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

## Community and dissemination

- [ ] Engage potential contributors around the conceptual model and use cases
- [ ] Discuss proposed applications with the relevant network teams before treating them as collaborative deliverables
- [x] Publish OAKE on OntoPortal-Astro
- [ ] Publish versioned releases on Zenodo
- [ ] Create the project website
- [ ] Present OAKE at conferences
- [ ] Build an international community
- [ ] Establish a feedback process from knowledge graph maintainers to the shared ontology

---

## Future integration and collaboration opportunities

The following candidates illustrate the intended breadth of OAKE. They are invitations to explore reuse and co-development, not confirmed partnerships, assigned releases or commitments to ingest data. Each candidate should be assessed against existing semantic resources, concrete use cases, reuse conditions and community interest.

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

Additional candidates may be proposed by their communities. ExoClock and AAVSO are particularly promising exploratory candidates for broadening the initial use cases into astrophysical research; no release is assigned to them.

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

These areas do not automatically require separate ontology modules. Amateur and professional astronomy are considered interconnected parts of the same astronomical knowledge ecosystem rather than separate modelling silos. Extensions will be introduced only when their scope and added value are demonstrated and cannot be adequately addressed through existing semantic resources.

---

## Long-term vision

💡 Develop OAKE as a modular semantic ecosystem that enables interoperability across worldwide astronomy by connecting people, organisations, infrastructures, instruments, observations, services and knowledge resources through shared semantic standards.

OAKE should enable questions and applications that are difficult to address when these resources remain semantically isolated, including use cases spanning amateur astronomy, professional astronomy, citizen science and other parts of the astronomical ecosystem.

This vision combines interoperable, independently maintained knowledge graphs at international, network and territorial scales, supported by a shared and progressively refined semantic model.
