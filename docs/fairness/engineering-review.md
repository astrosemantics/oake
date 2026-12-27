# Engineering review — issues #193–196

Baseline: release/0.1.4 at 1324f50 (ontology version 0.1.3). This is a preliminary repository review, not certification.

## Metadata architecture (#193)

The core and companion metadata are separate authoring files; all five published distributions already contain their union. The companion is not an independent ontology. The core points to the companion with rdfs:seeAlso. Release preparation, SHACL, multilingual tests and distribution tests depend on this split. Consolidation into one authoritative source requires coordinated changes to those consumers; do not simply concatenate files or remove the companion. Preserve RDF graph equivalence except explicitly reviewed metadata changes. Validate the complete graph separately from the logical core.

## OBO Foundry principles (#194)

Preliminary evidence inventory against the [principles](https://obofoundry.org/principles/fp-000-summary.html); exact current requirements and applicability still need verification. OBO membership is not claimed.

| Area | Repository evidence | Review status |
|---|---|---|
| Openness, format, identifiers | LICENCE, dist, persistent namespace | Evidence present; external resolution and licence scope review pending |
| Versioning, scope, documentation | CITATION.cff, CHANGELOG.md, VISION.md, RELEASING.md | Evidence present; formal assessment pending |
| Definitions, relations, naming | Core, multilingual tests, modelling principles | Partial evidence; term-level review pending |
| Reuse and collaboration | Semantic alignments, contribution and governance policies | Partial evidence; external adoption not established |
| Maintenance and notification | Release workflows, governance | Partial evidence; notification process review pending |
| Responsiveness and authority | Governance, issue process | Not independently assessed |

## Reuse-first (#195)

Core directly references PROV-O Entity and Activity, OWL-Time Interval and hasTime, ORG Organization, SKOS Concept and definition. These are not full imports. Candidate alignments in [semantic alignments](../semantic-alignments.md) must not be treated as implemented mappings. Local PROV-O STAR extraction demonstrated technical feasibility; OWL-Time and ORG extraction raised parsing concerns; SKOS extraction added no material logical axioms for selected terms. Defer public modules pending source licence, fidelity and persistent resolution checks. See [gap analysis](ofaire-gap-analysis.md).

## ROBOT (#196)

Existing CI and release workflow use ROBOT 1.9.8, OWL 2 DL profile validation and HermiT on the core. RDF round-trip and SHACL checks cover different requirements. No complete-distribution OWL DL result is claimed. Next: assess complete distribution profile, check named-class satisfiability and document intentional profile boundaries before making additional checks mandatory. Preserve existing release gates.
