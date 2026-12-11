# OAKE v0.1.0 — Lots 5B–5C: multilingual candidate review

Status: review candidate, not an accepted model or an official release.

## Baseline and decisions

The working tree combines the supplied repository snapshot `oake-main_202612111758.zip`, the consolidation archive `oake-consolidation-20261211-1758.zip`, and the earlier `oake-lot5b-validation.zip`. The current GitHub branch has not been checked. The package is incremental to the consolidation archive; apply the latter first if necessary.

The 15 existing candidate term IRIs and all non-annotation triples are retained for this review. In particular, `NetworkParticipation` and `RecognitionAward` denote records, as their definitions state. Their names are retained provisionally to avoid unnecessary changes to the pilot graphs; the final URI review remains open. This is not a decision that all 15 terms are indispensable. The recognition pilots demonstrate alternative external patterns; retain the candidate record terms for comparison until the final reuse decision. Schema.org Certification, CCCEV, ORG and PROV-O remain complementary, rather than being asserted equivalent to the candidate terms. No global imports or mappings are added.

Allsky and TESS/STARS4ALL remain the primary case studies. Dark Sky is a complementary pilot, not a bulk inventory in this release. OBSF/OBSI references remain selective; no new facility, instrument or phenomenon classes are introduced. Existing experimental graphs and queries are unchanged.

## Language coverage and review status

The existing English, French and Spanish term annotations are preserved verbatim. Arabic, Simplified Chinese, Russian, German, Italian, Portuguese, Japanese and Hindi labels and definitions have been added from the candidate English definitions using AI assistance. The Portuguese translations use European Portuguese. English ontology-level descriptive metadata were approved by the author, and French descriptive metadata were judged correct by the author. This does not imply approval of the domain term definitions or of the newly generated translations. Human linguistic review is not a release requirement; community corrections are welcome. Translation coverage is separate from semantic accuracy and review status.

| Language tag | Term labels | Term definitions | Status |
|---|---:|---:|---|
| en | 15/15 | 15/15 | Candidate reference definitions |
| fr | 15/15 | 15/15 | Existing candidate translation, not formally reviewed for these terms |
| es | 15/15 | 15/15 | Existing AI-assisted candidate translation |
| ar | 15/15 | 15/15 | AI-assisted |
| zh-Hans | 15/15 | 15/15 | AI-assisted |
| ru | 15/15 | 15/15 | AI-assisted |
| de | 15/15 | 15/15 | AI-assisted |
| it | 15/15 | 15/15 | AI-assisted |
| pt | 15/15 | 15/15 | AI-assisted |
| ja | 15/15 | 15/15 | AI-assisted |
| hi | 15/15 | 15/15 | AI-assisted |

## Validation

RDFLib 7.5.0 parsed the previous candidate (592 triples) and the multilingual candidate (832 triples). The graph difference consists solely of 240 new language-tagged annotations and one replacement of the ontology-level editorial note. No logical axioms were changed. Four OAKE classes and eleven OAKE object properties are retained. The candidate contains no domain individuals. The updated unit test checks exactly one non-empty label and definition per term in each target language, with case-insensitive language-tag comparison.

Run `python -m unittest discover -s tests -v`. The full local suite combines the latest supplied repository, consolidation and candidate files. 34 tests: 33 passed, one skipped (SHACL not implemented). No OWL reasoner, full CQ audit, live GitHub CI, external URI resolution, publication-date verification or human validation of the new translations was performed. CFF validation is not part of this unit test run.

## Remaining release gates

- Resolve the final reuse-first term decisions and the two record-class names before fixing their public IRIs. The generic `validDuring` relation is deliberately not a replacement for all temporal relations.
- Reconcile LOT-003 and production query patterns with the record-based candidate once approved.
- Specify SHACL fixture profiles, including unknown dates; distinguish reported facts from inferred continuity and avoid treating missing information as negative evidence.
- Validate OWL profile and consistency, complete competency-question coverage assessment, and verify the W3ID version and term resolution.
- Generate the three official distributions from the accepted source only, then populate verified release statistics and the actual issue date.
