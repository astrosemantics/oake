# OAKE v0.1.0 — Lot 5B candidate validation

**Status:** Review candidate, not an accepted model or official release. 2026-12-11.

## Basis and scope

The starting point is the supplied repository snapshot `oake-main_202612111045.zip` (commit `ce35d3748152381b6403058545b463c5fcd3c625`) with the supplied alignment and maturity review archives applied in that order. The current GitHub branch has not been fetched or checked. The core file is the previously proposed Lot 5B candidate, unchanged. No new OAKE-specific class or property is introduced by this package.

The cross-domain alignment pilots remain independent of the TBox: OBSF/OBSI are selective catalogue references, IVOA and WMO provide controlled terminology, and SOSA/SSN provides observation and deployment semantics. No global imports or identity equivalences are introduced. The candidate does not create Instrument, ObservingFacility, Observation or AtmosphericPhenomenon classes. The target model applies to professional, amateur and participatory contexts without separate taxonomies for those communities.

## Participation record: alternative to LOT-003

The existing activity-based fixture and query are deliberately preserved until the alternative is accepted. A new synthetic fixture tests a separately identified participation record. This distinguishes a membership or documented affiliation from an actual activity, an instrument deployment or an organisation's management of a network. A record describes a participating entity, a network, an optional controlled role, documented validity and source evidence. Instrument, facility and organisational participation use the same structure.

W3C ORG membership is retained for actual agent membership in an organisation; it does not by itself express membership of arbitrary devices in a non-organisational network. PROV-O `prov:used` and qualified association describe activity inputs and agent involvement rather than a generic affiliation. OWL-Time describes the interval. These considerations support testing the new record pattern, not a proof that no equivalent exists elsewhere (DOO and citizen-science resources still require review).

## Recognition records

The second synthetic fixture distinguishes the programme, programme administrator, awarding organisation, recipient, recognition type, level, grant or renewal activity, record and evidence. A year-only programme creation date uses `xsd:gYear`. Separate award records preserve the previous level after renewal. Undated records remain available for discovery but do not match a positive validity-at-date query. A programme and a certification awarded under it are not the same resource. Certification and criteria alternatives still need further evaluation before committing to the proposed terms.

## Validation and limits

The fixtures are entirely fictional. They neither assign membership periods to real Allsky or TESS-W stations nor assert real DarkSky or ANPCEN awards. The date query convention is inclusive beginning, exclusive end, with both UTC timestamps explicitly documented. Unknown boundaries do not match this query and do not imply absence of affiliation or recognition. The query casts the lexical value of OWL-Time `time:inXSDDateTimeStamp` to `xsd:dateTime` for comparison in RDFLib. This is a query convention, not a general OWL axiom.

| Requirement fragment | Test |
|---|---|
| CQ31, CQ42 | Instrument changes network over time; organisation and facility are discoverable; roles are distinct |
| CQ34–35 (temporal fragment) | Start/end boundary, gap, unknown validity |
| CQ39 | Source evidence attached to participation records |
| CQ45–46 | Programme creation at year precision, distinct administering and awarding authorities |
| CQ47–49 | Successive awards, changes in level, validity boundary, source records |
| NFR-07 / NFR-08 | Four classes, eleven object properties, no domain individuals in the TBox, en/fr/es labels and definitions |
| MP9 | All 15 proposed terms exercised in separate fixtures; this demonstrates use, not uniqueness or necessity |

Executed with RDFLib 7.5.0: `python -m unittest discover -s tests -v`. 16 test methods: 15 passed, one skipped (SHACL not implemented); seven new methods passed. Existing alignment and example regression tests also passed. Warnings from pyparsing and the existing Markdown-check regular expression remain; the latter should be corrected separately because it may fail to catch broken links. No OWL reasoner, full CQ audit, live GitHub CI, external identifier validation, release metadata validation or SHACL validation was performed.

## Next gates (historical review; see Lot 5C for the completed translation step)

1. Review the four classes and eleven properties and compare remaining reuse alternatives before accepting their IRIs. The earlier modelling decisions remain the justification baseline. Resolve the LOT-003 pattern change and update production queries/documentation once accepted.
2. Add the eight remaining target languages to the candidate terms, keeping AI-assisted translation status separate from linguistic coverage. English and French term annotations still require review independently of the already approved ontology metadata.
3. Test real permitted source records for the two observing networks and dark-sky programmes. CQ50 spatial containment and temporal overlap remain untested. Do not equate catalogue terms and physical facilities without evidence.
4. Add SHACL profiles and verify OWL 2 DL consistency, identifier resolution, release metadata and reproducible distributions before publishing.

## References

- W3C ORG: https://www.w3.org/TR/vocab-org/
- W3C PROV-O: https://www.w3.org/TR/prov-o/
- W3C OWL-Time: https://www.w3.org/TR/owl-time/
- CEH DOO: https://nerc-ceh.github.io/digital-objects-ontology/
