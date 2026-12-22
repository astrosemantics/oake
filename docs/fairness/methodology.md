# FAIRness assessment methodology

[FAIRness dashboard](../../FAIRNESS.md) · [Development roadmap](../../ROADMAP.md) · [OntoPortal-Astro](https://ontoportal-astro.eu/ontologies/OAKE)

## 1. Purpose

OAKE uses FAIR assessments to improve the findability, accessibility, interoperability and reusability of the ontology. Assessments support continuous improvement but do not replace scientific review, semantic validation or publication quality checks.

## 2. Assessment tools

| Tool | Assessment context | Scoring approach |
| --- | --- | --- |
| [O'FAIRe](https://github.com/agroportal/fairness) | [OntoPortal-Astro](https://ontoportal-astro.eu/ontologies/OAKE) | Weighted ontology metadata and service criteria |
| [FOOPS!](https://foops.linkeddata.es/) | Direct assessment of the persistent ontology URI; [LOV record](https://lov.linkeddata.es/dataset/vocabs/oake) for reference | Sum of individual check scores |

Compare results within each evaluator. Their tests, weights and inputs differ; scores must not be combined. SchemaScope findings are considered separately and are not collected by this dashboard.

## 3. Score interpretation

- **MAX1:** maximum assessable points under the evaluator implementation.
- **MAX2:** full theoretical maximum, including unsupported criteria.
- **Reported percentage:** percentage supplied by the evaluator, retained without recalculation when available.
- **Assessable achievement:** score divided by MAX1, multiplied by 100.
- **Improvement gap:** MAX1 minus the score.

Denominators are preserved for each assessment because evaluator coverage may change. For FOOPS!, individual checks are normalized to a maximum of one point. Historical percentages calculated from rounded scores are approximate.

O'FAIRe aggregate maxima come from the evaluator response. Question-level assessable maxima are inferred from the response and collector rules; their sums may differ from the aggregate maxima. Historical criterion-level and current question-level results should not be treated as directly equivalent.

An observation date indicates when a result was retrieved or recorded, not necessarily when it was calculated. Unknown or approximate historical dates are retained as such.

## 4. Automated monitoring and quality assurance

The [GitHub Actions workflow](../../.github/workflows/update-fairness.yml) collects both assessments daily and supports manual execution.

1. Run regression and robustness tests.
2. Retrieve and normalize evaluator responses, with retries and timeouts.
3. Verify ontology identity, reported version, schema and numerical consistency; reject versions older than the latest archived assessment for that evaluator.
4. Archive changed results in [history.json](../../data/fairness/history.json) and update [latest.json](../../data/fairness/latest.json). Unchanged results are skipped; collection failures prevent partial updates.
5. Regenerate the [dashboard](../../FAIRNESS.md) and its charts, then commit changes if needed.

The archive contains normalized assessments, not complete raw API responses. Record source commits, release DOIs, evaluator versions and original evidence separately when available. Distinguish the [concept DOI](https://doi.org/10.5281/zenodo.25158233) from release-specific DOIs.

Before release, verify persistent identifiers, multilingual coverage, RDF graph equivalence across distributions and citation metadata. After release, investigate indexing delays, service failures and evaluator changes before attributing score differences to ontology improvements.

## 5. Continuous improvement and governance

The [roadmap](../../ROADMAP.md) and dashboard describe improvement targets. O'FAIRe milestones refer to the reported percentage and do not determine release readiness. Prioritize meaningful improvements to metadata, access, semantic alignments, documentation and provenance rather than score optimization alone.

Do not introduce imports or equivalence axioms solely to increase FAIRness scores. Credit actual contributions, document shared decisions and obtain consent before publishing personal details. References to initiatives or individual participation do not imply adoption or institutional endorsement.

From the TESS-W pilot onwards, assess published knowledge graphs independently, recording maintainers, licences, access conditions, persistent identifiers, provenance, spatial and temporal coverage, validation results and compatible OAKE versions. Keep ontology FAIRness separate from graph-level assessments and data quality.

## 6. Discoverability and semantic disambiguation

Starting with OAKE v0.1.3, discoverability is supported by complementary ontology-level and documentation-level mechanisms:

- Multilingual semantic disambiguation using `schema:disambiguatingDescription` in all 11 supported languages.
- Explicit ontology naming and references to authoritative catalogue records.
- Multilingual HTML titles, descriptions, canonical URLs and `hreflang` annotations.
- Schema.org JSON-LD structured metadata distinguishing the ontology from its documentation.
- Open Graph metadata for consistent social sharing.
- Automatic generation of an XML sitemap.
- Automated regression tests for multilingual discovery metadata and backward compatibility.

These mechanisms complement FAIR Findability, particularly principles F2 and F4.

Search engine indexing, semantic disambiguation and discoverability should be monitored independently of automated FAIRness scores. Google Search Console may support this monitoring after deployment.

Improved discoverability does not necessarily imply higher FAIRness scores, increased search rankings, third-party adoption or scientific impact.

## References

- Amdouni, E., Bouazzouni, S. & Jonquet, C. (2022). [O'FAIRe makes you an offer: metadata-based automatic FAIRness assessment for ontologies and semantic resources](https://doi.org/10.1504/IJMSO.2022.131133). *International Journal of Metadata, Semantics and Ontologies*, 16(1), 16–46.
- Garijo, D., Corcho, O. & Poveda-Villalón, M. (2021). [FOOPS!: An Ontology Pitfall Scanner for the FAIR Principles](https://ceur-ws.org/Vol-2980/paper321.pdf). *ISWC 2021 Posters, Demos and Industry Tracks*, CEUR Workshop Proceedings, 2980.

## Related documents

[Governance](../../GOVERNANCE.md) · [Contributing guidelines](../../CONTRIBUTING.md) · [Modelling principles](../../MODELLING_PRINCIPLES.md) · [Changelog](../../CHANGELOG.md)
