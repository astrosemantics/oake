# OAKE Governance

## Purpose

This document describes the governance model of the Ontology for the Astronomical Knowledge Ecosystem (OAKE).

OAKE is developed as an open scientific project whose objective is to build a sustainable semantic foundation for describing and connecting the worldwide astronomy ecosystem.

The governance model is intended to evolve progressively as the project grows and new contributors join the initiative.

---

## Current governance

At its current stage, OAKE is maintained by a single maintainer.

### Maintainer

**Steven Piel**

The maintainer is currently responsible for:

- defining the project vision;
- coordinating development activities;
- reviewing proposed changes;
- managing releases;
- ensuring the long-term scientific and semantic consistency of the project.

---

## Guiding principles

OAKE is developed according to the following principles:

- openness;
- scientific transparency;
- semantic interoperability;
- reuse of existing standards whenever appropriate;
- FAIR principles;
- community collaboration;
- long-term sustainability.

---

## Decision-making

At the current stage, decisions are made by the maintainer.

Whenever possible, technical and scientific decisions are expected to be discussed openly with contributors and documented transparently.

As the project matures, decision-making will progressively evolve towards a more collaborative governance model.

---

## Communities of interest

OAKE aims to foster collaboration across existing astronomy and Semantic Web communities.

The project intends to engage with researchers, engineers and practitioners involved in areas such as:

- ontology engineering;
- Semantic Web technologies;
- knowledge graphs;
- FAIR digital objects;
- Virtual Observatory standards;
- professional astronomy;
- amateur astronomy;
- citizen science;
- dark-sky monitoring;
- astronomy education and outreach.

As the project develops, representatives from these communities will be invited to contribute to both the technical development and the governance of OAKE.

---

## Contributions

Contributions from the community are welcome.

Future contributors may participate by:

- proposing new concepts and ontology modules;
- reviewing ontology design;
- contributing documentation;
- reporting issues;
- suggesting improvements;
- developing software tools;
- contributing knowledge graph content.

Contribution guidelines are available in [CONTRIBUTING.md](CONTRIBUTING.md).

All proposed changes are reviewed through GitHub pull requests
and supported by automated quality and validation checks.

---

## Governance of shared and independent resources

The maintainer is responsible for OAKE releases, not for the scientific authority or operational availability of independently maintained graphs. Graph publishers retain responsibility for their identifiers, content, licences, access policies, corrections and lifecycle. Participation does not imply endorsement or transfer of ownership.

Document the scope, responsible organisation or agent, source attribution, compatible semantic versions and maintenance arrangements of each integrated graph. Resolve identity and mapping disagreements through documented evidence; retain competing assertions when appropriate. Respect consent, privacy and withdrawal requests, including limitations on redistribution of previously published information.

## Review and accountability

Proposals should identify affected modelling principles, requirements, competency questions, alternatives, dependencies and compatibility implications. Record the decision, rationale, evidence and unresolved limitations in issues or pull requests. Seek domain and language expertise where available; distinguish maintainer approval from independent scientific or linguistic validation.

The maintainer coordinates the quality and multilingual policies in [QUALITY_ASSURANCE.md](QUALITY_ASSURANCE.md) and [MULTILINGUALISM.md](MULTILINGUALISM.md). Future reviewers and domain editors may assume defined responsibilities without requiring central control of external graphs. Conflicts of interest and material disagreements should be disclosed and documented.

---

## Versioning and release policy

OAKE follows a versioning scheme based on Semantic Versioning
(MAJOR.MINOR.PATCH).

- MAJOR: significant or potentially breaking changes.
- MINOR: functional and semantic extensions.
- PATCH: corrections, documentation and metadata improvements.

During the initial 0.x development phase, backward
compatibility is assessed individually for each release.

### Persistent identification

Each published release must provide:

- A version-specific persistent W3ID identifier.
- A corresponding GitHub release and version tag.
- An archived version with a DOI through Zenodo.
- Version-specific RDF distributions.
- Documented changes in CHANGELOG.md.

### Version relationships

Ontology version metadata uses:

- `owl:versionIRI` to identify a specific version.
- `owl:versionInfo` to declare its version number.
- `owl:priorVersion` to identify the preceding version.
- `owl:backwardCompatibleWith` when compatibility is verified.
- `owl:incompatibleWith` when incompatibility is established.

Previously published releases and their identifiers
must remain accessible and unchanged.

### Release quality and FAIRness

Each release must be assessed against the applicable release gates in [QUALITY_ASSURANCE.md](QUALITY_ASSURANCE.md). The existing checks include:

- RDF syntax validation.
- OWL profile and consistency validation.
- SHACL and SPARQL regression testing.
- Multilingual coverage validation.
- FAIR metadata verification.
- Persistent identifier resolution checks.

FAIRness assessments are documented in
[FAIRNESS.md](FAIRNESS.md), an automatically generated dashboard. Its [methodology](docs/fairness/methodology.md) remains the reference for evaluator interpretation. Scores alone do not establish release readiness. Document any permitted exceptions and their follow-up before release; do not waive mandatory integrity checks.

---

## Community feedback and semantic stability

The maintainer is the contact for ontology feedback through the public GitHub issue tracker and is responsible for coordinating its review. Acknowledge and triage requests, record decisions and rationale, and identify deferred work without promising a fixed response time. Seek relevant scientific and linguistic expertise where needed.

Before releasing material semantic or compatibility changes, announce the proposal through the relevant public issue or pull request and notify known affected collaborators where practicable. Record the impact, migration guidance and unresolved concerns in the release notes.

Preserve the intended referent of each published term, including during 0.x development. If a change substantially alters that referent, mint a new IRI and document the relationship and migration; retain the old identifier and mark it deprecated where appropriate. Correcting a label or clarifying a definition without changing its referent does not require a new IRI. Review these decisions explicitly before release.

## Future governance

OAKE is intended to evolve from a maintainer-led project into a community-driven initiative.

The long-term objective is to establish an open governance model bringing together expertise from astronomy, ontology engineering, Semantic Web technologies and FAIR data.

As the project grows, the governance model may progressively include:

- multiple maintainers;
- domain editors;
- ontology reviewers;
- technical contributors;
- a scientific advisory board;
- a community steering committee.

The governance model will evolve progressively while preserving the project's scientific vision, openness, interoperability and long-term sustainability.

---

## Governance evolution

This governance document is itself part of the project and will evolve alongside OAKE.
