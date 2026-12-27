# OBO Foundry principles — OAKE review (#194)

Reviewed 2026-12-27 against the [official overview](https://obofoundry.org/principles/fp-000-summary.html), using the v0.1.3 ontology on the v0.1.4 release branch (baseline 8512ce9). This is an adapted engineering review, not an OBO submission or certification. Individual principle criteria have not been exhaustively audited.

| Principle | Assessment and evidence | Follow-up |
|---|---|---|
| P1 Openness | CC BY 4.0 licence; public repository | Preserve attribution and distinguish modified releases |
| P2 Format | OWL/RDF, five equivalent serializations | Validate RDF and logical projection separately |
| P3 Identifiers | Adapted: persistent w3id namespace, not OBO PURLs | Retain existing identifiers |
| P4 Versioning | Governance, release guide, changelog, version IRIs and archive policy | Verify published version links at release |
| P5 Scope | VISION and ORSD document scope | Review scope against each extension |
| P6 Definitions | Automated coverage: all 4 owned classes and 11 owned object properties have definitions in eleven languages | Independent linguistic and scientific review remains open |
| P7 Relations | Reuse-first policy, semantic alignments and documented modelling decisions; direct OWL-Time relation reuse | Review candidate relations individually; no automatic equivalences or RO submission claim |
| P8 Documentation | User, contributor, architecture and release documentation | Keep instructions aligned with implementation |
| P9 Independent users | Not demonstrated by this review | Record actual independent use with evidence, not registry listings |
| P10 Collaboration | Public issue and PR process, contribution policy | Seek external review |
| P11 Authority | GOVERNANCE identifies the maintainer | Explicit feedback responsibility added |
| P12 Naming | One class/property label collision in all eleven languages corrected; regression check added | Cross-ontology uniqueness not assessed; translations need review |
| P13 Change notification | Changelog and release process; advance notification policy added | Apply for material changes |
| P14 Guidelines | Listed in official navigation but not summarized in overview | Detailed applicability not assessed |
| P16 Maintenance | Governance, roadmap and issue tracking | Review scientific changes and feedback |
| P19 Stability | Versioning policy strengthened with referent preservation rule | Review semantic changes manually |
| P20 Responsiveness | Public participation channels; feedback handling policy added | Actual response performance not assessed |

## Concrete changes

The class `RecognitionProgramme` and relation `recognitionProgramme` previously shared primary labels in all eleven languages (ignoring case). The relation now has a relational label reflecting its existing definition. No IRI, definition, domain, range or logical axiom is changed. The new translations are proposals pending language review. The new offline tests check nonempty labels and definitions in all eleven languages, normalized label uniqueness within each language across owned terms, and `rdfs:isDefinedBy` ownership. They do not establish semantic correctness or uniqueness across external ontologies.

See [engineering review](engineering-review.md) for reuse and ROBOT experiments. No FAIR evaluator score increase is asserted.
