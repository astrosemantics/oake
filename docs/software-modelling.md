# Software modelling in OAKE

## 1. Purpose and scope

This document describes the modelling principles and candidate semantic patterns for representing software within the Ontology for the Astronomical Knowledge Ecosystem (OAKE).

It supports the development of OAKE v0.2.0 and the conceptual modelling audit conducted under [issue #168](https://github.com/astrosemantics/oake/issues/168).

The approach applies to amateur, professional, institutional and citizen-science astronomical observing systems.

## 2. Modelling principles

Software modelling in OAKE follows these principles:

- **Reuse-first:** prioritize existing semantic resources.
- **Software-agnostic:** remain independent of specific software products.
- **Hardware-agnostic:** support heterogeneous computing and instrumental platforms.
- **Network-agnostic:** remain independent of specific observing networks.
- **Source-agnostic:** support heterogeneous metadata sources.
- **Temporal awareness:** preserve historical configurations and technologies.
- **Provenance awareness:** document the origin and context of metadata.

## 3. Software identity

OAKE distinguishes between:

- Software products.
- Software development projects.
- Source code repositories.
- Software versions and editions.
- Deployed software instances.
- Software configurations.
- Software components and dependencies.

These entities may have independent identifiers, contributors, licences and lifecycle information.

A software product must not be systematically identified with its source code repository.

## 4. Versions and editions

The model should support:

- Published software versions.
- Release dates.
- Version histories.
- Free, commercial and professional editions.
- Historical and discontinued versions.
- Firmware versions.

Software editions and software versions represent distinct concepts.

## 5. Deployment and configuration

An observing system may use one or several software components.

Software deployment should distinguish:

- The software product.
- The deployed version.
- The installed instance.
- Its configuration.
- Its execution environment.
- Its period of use.

Software upgrades, replacements or migrations do not necessarily change the persistent identity of an observing system.

Historical configurations should remain representable.

## 6. Technical compatibility

The model should distinguish declared compatibility from actual deployment characteristics.

Relevant information includes:

- Supported operating systems.
- Actual operating systems.
- Processor architectures.
- Computing platforms.
- Compatible instruments.
- Hardware requirements.
- Software dependencies.

Compatibility may vary between software versions.

## 7. Software capabilities and activities

Software capabilities must be distinguished from activities actually performed.

Examples include:

- Image acquisition.
- Image processing.
- Timelapse generation.
- Keogram generation.
- Star trail generation.
- Cloud coverage estimation.
- Meteor detection.
- Environmental monitoring.
- Instrument control.
- Data publication.

The availability of a capability does not imply that it is enabled or used in a particular deployment.

## 8. Software lifecycle

OAKE should support both contemporary and historical software solutions.

Software lifecycle information may include:

- Initial release.
- Active development.
- Maintenance.
- Suspension.
- Deprecation.
- Discontinuation.
- Abandonment.
- Unknown status.

Software development status must be distinguished from the operational status of a deployed instance.

Discontinued software may remain operational within an observing system.

Lifecycle assertions should retain their documentary provenance and temporal context.

## 9. Software lineage

The model should support software evolution and relationships, including:

- Forks.
- Mirrors.
- Ports.
- Extensions and plugins.
- Dependencies.
- Successor projects.
- Software replacements.
- Code derivation.

A derived software project may develop its own identity, governance, licensing, version history and lifecycle.

Repository-level derivation must be distinguished from software product-level derivation.

## 10. Metadata provenance

Software metadata may originate from:

- Official websites.
- Source code repositories.
- Technical documentation.
- Scientific publications.
- External catalogues.
- Archived web resources.
- Observing system operators.

Metadata may be incomplete, outdated or contradictory.

The model should preserve, where available:

- Documentary sources.
- Access dates.
- Publication dates.
- Temporal validity.
- Attribution.
- Historical evidence.

Missing information must not be interpreted as evidence of absence.

## 11. Vocabulary reuse

The following semantic resources are candidates for reuse:

| Vocabulary | Intended scope |
|---|---|
| Schema.org | Software products, versions and technical metadata |
| CodeMeta | Research software metadata |
| PROV-O | Provenance, derivation and activities |
| PAV | Versioning and attribution |
| OWL-Time | Temporal information |
| SPDX | Software licensing |
| SOSA/SSN | Observing systems and procedures |
| SWO | Specialized software modelling |
| DOAP | Software projects |
| RepoStatus | Development lifecycle status |
| Software Heritage | Software preservation and lineage |

Candidate terms must be evaluated against their official definitions before adoption.

Vocabulary reuse does not necessarily require an OWL import.

New OAKE-specific terms should only be introduced when existing semantic resources cannot adequately address validated requirements.

## 12. Validation use cases

### 12.1. Real-world observing systems

The initial validation corpus includes four all-sky observing systems:

| Observing system | Location | Software |
|---|---|---|
| Alnitak | Kersaint-Plabennec, France | Allsky |
| Chelmsford Skies | Chelmsford, United Kingdom | indi-allsky |
| GEVEX | Vimoutiers, France | AllSkEye |
| Pointe du Diable | Plouzané, France | To be identified |

### 12.2. Extended software ecosystem

Additional software solutions provide complementary conceptual validation cases:

- Caelum.
- frankAllSkyCam.
- Meteotux Pi.
- RPi Meteor Station.
- UFOCapture.

This list is illustrative and non-exhaustive.

### 12.3. Historical software

Meteotux Pi provides a reference case for validating:

- Historical software existence.
- Archived documentation.
- Software versions and editions.
- Historical technical compatibility.
- Lifecycle assertions.
- Third-party installation scripts.
- Conflicting or incomplete metadata.

### 12.4. Software lineage

Documented software forks and derived projects will be selected to validate software and repository lineage patterns.

### 12.5. Cross-domain validation

The proposed patterns should remain applicable to other astronomical observing systems, including TESS-W photometers and their associated firmware and software ecosystems.

## 13. Implementation and validation

The proposed modelling patterns will be progressively evaluated through:

- RDF examples.
- Competency questions.
- SPARQL queries.
- SHACL validation.
- Cross-system interoperability tests.
- Documentation of modelling decisions.

Changes to the OAKE ontology will only be introduced when justified by validated requirements.

## 14. Document status

This document is a working modelling specification for OAKE v0.2.0.

Semantic patterns, vocabulary selections and implementation decisions remain subject to review and validation.