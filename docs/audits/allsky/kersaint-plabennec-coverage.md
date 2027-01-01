# Kersaint-Plabennec — initial semantic coverage (K02)

Issue #167 | 1 January 2027 | Local draft; not approved for publication.

The reconstructed [inventory](kersaint-plabennec-inventory.csv) contains 83 entries. It follows the Chelmsford column structure but is not a recovered copy of the earlier archive. P1 refers to the inspected baseline graph; P2–P4 are reconstructed from the prior conversation summary, not independently rechecked against original messages or screenshots. P0 marks unresolved information. Confirm source locators before factual publication. The baseline graph remains unchanged.

## Candidate coverage

These are proposed modelling patterns, not demonstrated coverage or executed competency questions. Categories are non-exclusive.

| ID | Requirement | Candidate coverage | Assessment |
|---|---|---|---|
| KQ-01 | Persistent station identity | EXPERIMENTAL | Separate station from system and support |
| KQ-02 | System continuity | REUSE + EXPERIMENTAL | SOSA/SSN and PROV-O; no replacement inferred |
| KQ-03 | Physical components | REUSE | SOSA/SSN, SAREF; distinguish models and instances |
| KQ-04 | Configuration records | EXPERIMENTAL | Evaluate model D |
| KQ-05 | Trial ordering | REUSE | OWL-Time; preserve relative order |
| KQ-06 | Deployment dates | REUSE / PARTIAL | SOSA/SSN and OWL-Time; retain approximate precision |
| KQ-07 | Fabrication | REUSE | PROV-O activities and entities |
| KQ-08 | Shared infrastructure | REUSE + EXPERIMENTAL | Distinct masts and systems |
| KQ-09 | Software lifecycle | REUSE + EXPERIMENTAL | Separate project, release and installation |
| KQ-10 | Acquisition settings | EXPERIMENTAL | Configured interval is not observed cadence |
| KQ-11 | Observation metadata | REUSE / PARTIAL | SOSA/SSN; screenshot is documentary evidence |
| KQ-12 | Derived indicators | REUSE / PARTIAL | Distinguish derived quantities from observations |
| KQ-13 | Products | REUSE + EXPERIMENTAL | Separate products and individual observations |
| KQ-14 | Archive and licensing | REUSE / PARTIAL | DCTERMS/DCAT; licence unknown |
| KQ-15 | Network participation | NATIVE candidate | Evaluate OAKE network participation; map listing is not formal membership |
| KQ-16 | Web services | REUSE candidate | Evaluate DCAT; no API asserted |
| KQ-17 | Combined interface | EXPERIMENTAL | Separate Allsky and TESS services |
| KQ-18 | Operational status | EXPERIMENTAL | Outage distinct from deployment and service availability |
| KQ-19 | Provenance | REUSE + EXPERIMENTAL | PROV-O and documentary evidence IDs |
| KQ-20 | Privacy | PARTIAL | Municipality only; review legacy identifiers and links |
| KQ-21 | Validation | GAP | K03–K07 tests pending |

## Reconciliation and privacy

The later operator account supplies indoor-before-window ordering and corrects the earlier 1.85 mm lens report. Keep the original baseline for reproducibility. Exact deployment dates, fault diagnosis and unknown software versions must not be invented. The screenshot timestamps remain as reported. No precise location, private hostname or submunicipal identifier is included here. Review legacy graph identifiers, Git history, external links and media metadata before publication. No raw screenshots are distributed.

## Next step

K03 will evaluate the chronology and evidence precision; K04–K07 will test the candidate model. No RDF or core ontology change is made in K02.
