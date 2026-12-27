# Changelog

All notable changes to OAKE are documented in this file.

The format is based on Keep a Changelog, and the project
aims to follow Semantic Versioning.

## [Unreleased]

## [0.1.4] - 2026-12-27

Ontology Quality and Metadata Consolidation.

This release strengthens ontology engineering practices, metadata architecture, FAIRness and automated quality assurance.

### Added

- Machine-actionable landing page and discovery metadata.
- Systematic O'FAIRe assessment gap analysis (#198).
- OBO Foundry principles review (#194).
- Additional automated semantic and metadata regression tests.

### Changed

- Consolidated ontology axioms and descriptive metadata into a single authoritative Turtle source (#193).
- Strengthened modelling principles and governance documentation.
- Consolidated the reuse-first strategy (#195).
- Strengthened ROBOT and HermiT validation (#196).
- Introduced a generated logical projection for OWL 2 DL validation.

### Fixed

- Distinguished the recognitionProgramme property label from the corresponding class label in all 11 supported languages.

### Compatibility

- Backward compatibility with OAKE v0.1.3.
- No changes to existing class or property IRIs.
- No changes to logical axioms.
- No additional ontology imports.
- No migration of existing instance data required.
- The authoritative ontology source is now `ontology/oake.ttl`.

## [0.1.3] - 2026-12-22

FAIRness and Semantic Engineering Foundations.

This release establishes automated, version-aware FAIRness monitoring, strengthens ontology discoverability and consolidates sustainable semantic engineering and publication practices.

### Added

- Automated monitoring of external ontology registries and persistent identifiers (#142).
- Version-aware O'FAIRe assessment retrieval and scoring reference comparison.
- Structured monitoring reports, JSON Schema validation and execution provenance.
- Explicit ontology maturity status using `mod:status`, with SHACL validation (#143).
- Multilingual semantic disambiguation using `schema:disambiguatingDescription` in all 11 supported languages (#144).
- OntoPortal-Astro catalogue and registration metadata.
- Multilingual HTML discovery metadata, canonical URLs and hreflang annotations.
- Enhanced Schema.org JSON-LD structured metadata.
- Open Graph metadata and automatic XML sitemap generation.
- Automated FAIRness dashboard and persistent assessment history for O'FAIRe and FOOPS! (#147).
- Automated FAIRness charts and historical comparisons.
- Regression tests for multilingual discovery metadata.

### Changed

- Improved ontology naming and discoverability in the README.
- Extended FAIRness assessment methodology and governance documentation.
- Strengthened automated quality assurance and external service monitoring.
- Consolidated version-aware FAIRness reporting and assessment interpretation.

### Fixed

- Removed the obsolete overall architecture diagram and corrected duplicated WIDOCO illustrations across all 11 languages (#151).

### Compatibility

- Backward compatibility with OAKE v0.1.2.
- No changes to native class or property IRIs.
- No changes to the core conceptual model.
- No additional ontology imports.
- No new equivalence axioms.

## [0.1.2] - 2026-12-20

FAIRness consolidation, semantic interoperability and publication improvements.

This release strengthens ontology metadata, discoverability,
persistent access and publication workflows without changing
the core conceptual model.

### Added

- Catalogue registration metadata for LOV and FAIRsharing.
- Zenodo concept DOI and structured DataCite identifier metadata.
- Explicit semantic alignment declarations with PROV-O and OWL-Time.
- Extended ontology engineering tool and provenance metadata.
- RDF content negotiation at the persistent W3ID namespace.
- Explicit declarations of five RDF serialization formats:
  Turtle, RDF/XML, JSON-LD, N-Triples and N3.
- Bidirectional relationships between alternative RDF distributions.
- Ontology hierarchy property and depth metadata.
- References to relevant astronomical community initiatives:
  STARS4ALL, Allsky and DarkSky International.
- Automated ontology version consistency checks.

### Changed

- Extended declarations of reused metadata vocabularies.
- Refined ontology engineering methodology metadata.
- Distinguished catalogue identifiers from registration records.
- Consolidated ontology relationship declarations.
- Improved DOI modelling using DataCite and Literal Reification.
- Updated editorial notes concerning persistent access.
- Extended automated version updates for RDF distributions.
- Enabled release preparation dry runs from feature branches.
- Updated the long-term development roadmap and governance objectives.

### Compatibility

- Backward compatibility with OAKE v0.1.1.
- No changes to native class or property IRIs.
- No changes to the core conceptual model.
- No additional ontology imports.
- No new equivalence axioms.

## [0.1.1] - 2026-12-13

FAIRness and publication foundations.

This release improves ontology metadata, international
accessibility, documentation and publication readiness
without introducing changes to the conceptual model.

### Added

- Ontology logo and architectural depiction metadata.
- Ontology usage and reuse guidelines (USAGE.md).
- FAIRness assessment and improvement roadmap (FAIRNESS.md).
- Project changelog (CHANGELOG.md).
- Multilingual competency questions covering all 11 supported
  languages (50 questions, 550 language-tagged formulations).
- Automated multilingual metadata validation.
- Ontology formality level metadata.
- Alternative RDF distribution references.
- Ontology accrual policy, method and periodicity.
- Ontology maintainer metadata.
- PROV-O development provenance metadata.
- Ontology engineering methodology metadata.
- Intended ontology task metadata.
- Open access rights using the COAR controlled vocabulary.
- Explicit declarations of reused semantic vocabularies.
- Specialization relationships with PROV-O and OWL-Time.
- Previous version and backward compatibility declarations.

### Changed

- Improved citation metadata in preparation for Zenodo DOI registration.
- Updated README and ontology access information.
- Updated governance and contribution documentation.
- Updated development roadmap.
- Extended ontology engineering tool metadata.
- Harmonized ontology version metadata.

### Compatibility

- Backward compatibility with OAKE v0.1.0.
- No changes to native class or property IRIs.
- No changes to the conceptual model.
- No additional ontology imports.
- No new equivalence axioms.

## [0.1.0] - 2026-12-12

Initial public release of OAKE.

### Added

- Lightweight, modular and reuse-first semantic architecture.
- 4 native classes and 11 native object properties.
- Multilingual labels and definitions in 11 languages.
- 50 competency questions.
- Allsky, TESS-W and Dark Sky pilot use cases.
- FAIR-oriented ontology metadata.
- Persistent ontology URI through W3ID.
- Automated SHACL validation.
- OWL 2 DL profile validation.
- HermiT consistency checking of the ontology core.
- Automated RDF distributions in Turtle, RDF/XML and JSON-LD.
- Scientific and technical documentation.

[Unreleased]: https://github.com/astrosemantics/oake/compare/v0.1.4...HEAD
[0.1.4]: https://github.com/astrosemantics/oake/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/astrosemantics/oake/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/astrosemantics/oake/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/astrosemantics/oake/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/astrosemantics/oake/releases/tag/v0.1.0
