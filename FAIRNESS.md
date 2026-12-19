# FAIRness assessment and improvement

[Development roadmap](ROADMAP.md#fairness-and-publication) · [Open governance](ROADMAP.md#building-open-governance) · [OntoPortal-Astro](https://ontoportal-astro.eu/ontologies/OAKE)

**Published baseline** [OAKE v0.1.1](https://doi.org/10.5281/zenodo.25158234) · **Next assessment** v0.1.2, after publication and indexing

OAKE uses FAIR assessments to improve how people find, access, combine and reuse the ontology. The [roadmap](ROADMAP.md) sets release objectives. This document records the evidence, outstanding questions and checks for each release.

## Assessment tools

| Tool | OAKE assessment context | What the score represents |
| --- | --- | --- |
| [O'FAIRe](https://github.com/agroportal/fairness) · [Method](#references) | [OntoPortal-Astro record](https://ontoportal-astro.eu/ontologies/OAKE) | Weighted criteria for ontology metadata and services, including what the portal can evaluate |
| [FOOPS!](https://foops.linkeddata.es/) · [Method](#references) | [Linked Open Vocabularies (LOV) entry](https://lov.linkeddata.es/dataset/vocabs/oake) | Sum of the 24 individual test scores recorded for v0.1.1 |

The results are snapshots. The tools use different tests, weights and inputs. Compare releases within each tool and investigate differences at the test level. Do not combine the two scores.

## Assessment history

### O'FAIRe

The O'FAIRe results below were observed on OntoPortal-Astro. An observation date records when a result was seen. The portal may have calculated it earlier.

| OAKE version | Observed | Score | Change | Portal display | Share of assessable points | Gap to MAX1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 0.1.0 | 2026-12-13 | 282.39 | — | 59% | 69.55% | 123.61 |
| 0.1.1 | December 2026 | 327.39 | +45.00 | 68.0% | 80.64% | 78.61 |

- **MAX1** is the maximum assessable under the implementation recorded for these assessments (406 points).
- **MAX2** is the full framework maximum, including unsupported criteria (481 points). The difference of 75 points is outside the assessable total.
- **Portal display** preserves the percentage shown by the portal. **Share of assessable points** divides the observed score by MAX1. Preserve the denominators with each future assessment if the framework changes.

The exact observation day for v0.1.1 was not recorded. No score has been assigned to v0.1.2.

### Detailed O'FAIRe assessment

The gap column compares v0.1.1 with MAX1. A zero gap means that all currently assessable points for that criterion were obtained.

| Criterion | v0.1.0 | v0.1.1 | Change | Gap | MAX1 | MAX2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| F1 | 30 | 41 | +11 | 0 | 41 | 41 |
| F2 | 27 | 27 | 0 | 0 | 27 | 27 |
| F3 | 21 | 21 | 0 | 0 | 21 | 21 |
| F4 | 0 | 0 | 0 | 16 | 16 | 24 |
| A1 | 37 | 37 | 0 | 6 | 43 | 43 |
| A1.1 | 28 | 28 | 0 | 0 | 28 | 28 |
| A1.2 | 22 | 22 | 0 | 0 | 22 | 22 |
| A2 | 20 | 20 | 0 | 0 | 20 | 20 |
| I1 | 33 | 38 | +5 | 4 | 42 | 44 |
| I2 | 3.39 | 10.39 | +7.00 | 11.61 | 22 | 32 |
| I3 | 7 | 7 | 0 | 0 | 7 | 33 |
| R1 | 7 | 7 | 0 | 1 | 8 | 35 |
| R1.1 | 26 | 34 | +8 | 3 | 37 | 37 |
| R1.2 | 15 | 29 | +14 | 7 | 36 | 38 |
| R1.3 | 6 | 6 | 0 | 30 | 36 | 36 |
| **Total** | **282.39** | **327.39** | **+45.00** | **78.61** | **406** | **481** |

Five criteria account for the entire gain. R1.2 improved by 14 points, F1 by 11, R1.1 by 8, I2 by 7 and I1 by 5. No criterion declined.

### FOOPS! for v0.1.1

The recorded result was **23.67 out of 24** (98.63% calculated from the recorded values). The assessment date was not recorded. This is the first FOOPS! baseline available here.

| FAIR dimension | Test identifiers | Score | Maximum |
| --- | --- | ---: | ---: |
| Findability | `PURL1`, `URI1`, `VER1`, `VER2`, `URI2`, `OM1`, `FIND1`, `FIND2`, `FIND3` | 9 | 9 |
| Accessibility | `CN1`, `FIND_3_BIS`, `HTTP1` | 3 | 3 |
| Interoperability | `RDF1`, `VOC1`, `VOC2` | 3 | 3 |
| Reusability | `DOC1`, `OM2`, `OM3`, `VOC3`, `VOC4`, `OM4.1`, `OM4.2`, `OM5.1`, `OM5.2` | 8.67 | 9 |
| **Total** | **24 tests** | **23.67** | **24** |

**OM3** (detailed ontology metadata) scored **0.67/1**. The other 23 tests each scored 1/1. For v0.1.2, inspect the evaluator's detailed output before changing status, DOI or catalogue references. Check that identifiers describe the correct version. The aggregate score alone cannot identify the missing metadata.

Two results illustrate why the checks should be read separately.

- **Discoverability.** FOOPS! FIND2 and FIND3 received full credit. O'FAIRe F4 still scored 0/16 assessable points. Check which catalogues and registration thresholds each evaluator recognises.
- **Access.** FOOPS! CN1 received full credit for HTML and RDF negotiation. O'FAIRe A1Q3 credited six formats out of the eight needed for full points.

## Improvement priorities for v0.1.2

The [release checklist](ROADMAP.md#v012-checklist) covers publication. The checks below address the remaining assessment gaps. Priorities reflect usefulness and feasibility. A gap does not predict the points an action will earn.

| Priority | Criterion | Check and evidence to retain |
| --- | --- | --- |
| P1 | F4 | Check LOV, FAIRsharing, BARTOC, Zenodo, OpenAIRE, OntoPortal-Astro and Bioregistry. Distinguish catalogue records from archived releases. Record public identifiers, resolution dates and whether O'FAIRe recognises each entry. Track pending requests separately. |
| P1 | R1.3 | Cite documented uses and confirmed endorsements separately. Record criteria outside OAKE's scope, including OBO Foundry membership, without asserting unsupported affiliations. |
| P2 | I2 | Check vocabulary reuse, provenance of alignments and metadata vocabularies against actual RDF usage. Justify any import or equivalence independently of its score. See [O'FAIRe issue #58](https://github.com/agroportal/fairness/issues/58). |
| P2 | R1.2 | Verify contributor roles, provenance, maintenance policy, tools and methodology. Credit funding only where documented. |
| P3 | A1Q3 | The v0.1.1 assessment credited six negotiation formats (18/24). Test the ontology IRI with explicit HTTP Accept headers. Record redirects, final media types and parse results. Check which representations the evaluator recognises. See [O'FAIRe issue #48](https://github.com/agroportal/fairness/issues/48). |
| P3 | I1Q5 | The portal displayed dct:hasFormat values and a null dct:isFormatOf value but awarded 0/4. Verify distribution links and the direction of each relationship. Retest after indexing and retain evidence of any mismatch. |
| P3 | R1.1 | Check that licence, rights holder, permissions and usage guidance are consistent across RDF, documentation and archived files. |
| P4 | R1 | Check whether hierarchy and obsolete-term metadata apply to the model. Add them only when the corresponding structure exists. |

### Assessment procedure

1. Record the version IRI, source commit, release DOI, input URL or file, tool, assessment date and tool version when available. Verify which version the portal actually indexed.
2. Run publication checks before release. Verify persistent identifiers, multilingual coverage, RDF graph equivalence across distributions and citation metadata. Distinguish the [concept DOI](https://doi.org/10.5281/zenodo.25158233) from each release DOI.
3. After publication, retain the assessment evidence and compare criteria with the preceding release. Separate ontology changes from evaluator changes, indexing delays and service failures.
4. Record FOOPS! and SchemaScope findings independently, with their own scales and input versions. Investigate discrepancies before changing the ontology. No results from either tool are included in the O'FAIRe table.

## O'FAIRe targets

The original targets refer to the percentage displayed by O'FAIRe. They guide prioritisation and do not determine release readiness.

| Milestone | Target | Status at v0.1.1 |
| --- | ---: | --- |
| Initial baseline | 59% | Recorded for v0.1.0 |
| Short term | 67% | Reached |
| Intermediate | 70% | Open |
| Long term | 76% | Open |

## Governance and independent knowledge graphs

The [1.0.0 governance objectives](ROADMAP.md#open-governance-and-participation) require evidence of contributions and shared decisions. Credit contributors for the work they actually performed, including scientific review, translations, documentation and testing. Link changes to public decisions or agreed summaries. Obtain consent before publishing personal details. Individual participation does not imply organisational endorsement.

From the TESS-W pilot onwards, assess each published knowledge graph independently. Record its maintainer, licence, access conditions, persistent identifiers, provenance, spatial and temporal coverage, validation results and compatible OAKE version. Keep ontology scores separate from data quality and graph-level assessments.

## References

- Amdouni, E., Bouazzouni, S. & Jonquet, C. (2022). [O'FAIRe makes you an offer: metadata-based automatic FAIRness assessment for ontologies and semantic resources](https://doi.org/10.1504/IJMSO.2022.131133). *International Journal of Metadata, Semantics and Ontologies*, 16(1), 16–46.
- Garijo, D., Corcho, O. & Poveda-Villalón, M. (2021). [FOOPS!: An Ontology Pitfall Scanner for the FAIR Principles](https://ceur-ws.org/Vol-2980/paper321.pdf). *ISWC 2021 Posters, Demos and Industry Tracks*, CEUR Workshop Proceedings, 2980.

## Related documents

- [Governance](GOVERNANCE.md)
- [Contributing guidelines](CONTRIBUTING.md)
- [Modelling principles](MODELLING_PRINCIPLES.md)
- [Changelog](CHANGELOG.md)
