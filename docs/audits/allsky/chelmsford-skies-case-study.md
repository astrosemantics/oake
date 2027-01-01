# Chelmsford Skies: a semantic modelling case study for OAKE

**Status:** Draft — pending operator review; not approved for publication  
**Date:** 31 December 2026  
**Context:** OAKE v0.1.4, issue [#167](https://github.com/astrosemantics/oake/issues/167), audit branch `audit/167-allsky-case-studies`, snapshot `8bbd314`.

## 1. Abstract

This case study evaluates the representation of a real amateur astronomical observing station using the Ontology for the Astronomical Knowledge Ecosystem (OAKE), reused vocabularies and experimental application terms. Chelmsford Skies provides a longitudinal example of a continuing observing system whose hardware, software and supporting infrastructure have evolved since 2015. Operator statements and a sample of published nightly metadata were transformed into six complementary RDF graphs containing 565 explicit triples. Ten regression scripts passed in a recorded local execution, including documentary integrity, OWL-RL reasoning and SHACL validation. The results support the feasibility of the application pattern, rather than demonstrating that the existing OAKE core alone covers every requirement. Operator review and publication approval remain outstanding.

## 2. Objectives and scope

The audit examines persistent identity, configuration history, environmental monitoring, software lineage, published products and documentary provenance. It asks whether these dimensions can be connected without conflating physical equipment, documentary descriptions, system states or deployments, and without inventing missing information. The core ontology is unchanged. The experiment is not a scientific assessment of image quality, calibration, observational completeness or operational availability.

## 3. Observing station

Chelmsford Skies is located in Chelmsford, Essex, United Kingdom, at the geographic precision authorised for this review. The operator reports continuity of both the station and the observing system across a change from Mk I to Mk II.

| Period or milestone | Operator-reported information |
|---|---|
| Around February 2015 | Initial Mk I operation, QHY5L-II monochrome camera and fisheye optics; EZPlanetary and Blue Iris used for acquisition and viewing/recording. |
| 25 June 2015 | Full-time use associated with the operational roll-off-roof observatory. |
| October 2026 | Mk II replacement, QHY5L-II Colour camera, new mast, redesigned enclosure and active dew control. |
| Mk II era | Dell OptiPlex 3060 Micro, Debian 13, development fork of INDI-AllSky, exposure/gain workaround, ESP32-based monitoring and control. |

The operator reports continued imaging despite failed dew control and a cracked dome, and no significant interruption at transition. These statements do not establish gap-free acquisition. Exact handover time, validity bounds and downtime remain unknown.

## 4. Evidence and methodology

The [inventory](chelmsford-skies-inventory.csv) contains 92 entries: 63 operator statements, 17 findings from one JSON response and 12 open or unverified entries. The latter are excluded from factual exports. The [coverage audit](chelmsford-skies-coverage.md) defines source codes and competency-question mappings. Evidence is classified before transformation; RDF graphs are then tested individually and together. The documentary overlay links records to evidence identifiers and source resources without claiming triple-level attribution.

| Code | Source |
|---|---|
| P1 | [Operator statement, 29 December 2026](https://github.com/AllskyTeam/allsky/discussions/5828#discussioncomment-20889032) |
| P2 | [Operator follow-up, 31 December 2026](https://github.com/AllskyTeam/allsky/discussions/5828#discussioncomment-20945517) |
| P3 | [System continuity statement, 18 December 2026](https://github.com/AllskyTeam/allsky/discussions/5828#discussioncomment-20529443) |
| J1 | [Nightly metadata, day_date 2026-12-29](https://chelmsfordskies.co.uk/api/nightly/night/2026-12-29), inspected 31 December 2026 |

The source links are documentary references, not a fresh verification of their current contents. The JSON endpoint is mutable; the inspected response is identified by its recorded SHA-256 digest and revision.

## 5. Semantic modelling approach

| Graph (filename suffix) | Explicit triples | Representation |
|---|---:|---|
| identity | 38 | One station record role, one continuing system, two configuration records, two camera records and a documented Mk II mast. |
| history | 43 | Two states specialising the same system, separate replacement and fault reports, approximate month and dated milestone. |
| environment | 65 | Four reported sensor roles, six property links and a separate weather station with two property links. |
| software | 89 | Software products, installations, fork lineage, execution environment, controllers and messaging roles. |
| nightly | 103 | Response revision, product entries, media roles and reported digests. |
| provenance | 227 | Documentary evidence records, source links and pending review status. |
| **Total** | **565** | Six complementary graphs. |

All graph filenames follow `chelmsford-skies-<suffix>.ttl`. Experimental identifiers use `https://example.org/oake/audit167/chelmsford/`; they are not published OAKE terms.

### Identity and temporal evolution

The station is independent of its physical support (experimental E3 pattern). A configuration record describes a system and, in the historical graph, a state. `prov:specializationOf` connects states to the continuing system. No equality or formal inequality between station and system is asserted. The initial approximate month is not an interval bound; the exact full-time milestone and month-level replacement evidence retain different precision. No deployment count or validity interval is fabricated. Cameras may also be inferred as SOSA systems; the single continuing system is a documentary role, not a global count of all system instances.

### Environmental monitoring and software

SEN0385 (SHT31), Hydreon RG-9, BME688 and SHT41 represent reported sensor roles, not verified serialised devices or exhaustive equipment counts. External air and enclosure properties are separated; rain presence is distinct from rainfall. Netatmo is represented separately. SOSA/SSN and SAREF describe capabilities, not measured observations. Software products are distinguished from installations and source code; the fork is represented using PROV derivation. MQTT is distinguished from the broker and Home Assistant execution context. The deployed release and exact controller count are not asserted.

### Published nightly products

J1 reports schema version 1, revision 179, base revision 178 and generation time 2026-12-30T07:36:46Z. Six product entries are available (keogram, panorama still, panorama timelapse, star trail, timelapse and timelapse still); star-trail timelapse is not produced and is reported as outside scope. Eight media roles carry six distinct reported hashes. Four source-digest matches were checked as documentary evidence, not proof of actual processing execution. The response digest was checked against the local sample; media bytes were not checked. Recorded coverage, closure time and late-row status are preserved separately because their relationship remains unresolved. Playback frame rate is not acquisition cadence. Operator-reported approximate cadence is 15 seconds by day and 17 seconds by night; local database time and published UTC are distinct contexts.

## 6. Experimental validation results

The supplied regression JSON records execution starting at 2026-12-31T15:44:57.893086Z. Every script returned zero and PASS.

| Test | Scope | Result | Seconds |
|---|---|---|---:|
| T14.1 | Identity | PASS | 1.885 |
| T14.2 | History | PASS | 1.970 |
| T14.3 | Environment | PASS | 4.662 |
| T14.4 | Software | PASS | 3.869 |
| T14.5 | Nightly transformation | PASS | 3.657 |
| T14.6a | Assembly | PASS | 0.235 |
| T14.6b | Provenance | PASS | 0.209 |
| T14.6c | Privacy screening | PASS | 0.229 |
| T14.6d | SHACL | PASS | 4.203 |
| T14.6e | SHACL controls | PASS | 0.565 |
| **T14.6f** | **Regression total** | **10/10 PASS** | **21.487** |

The execution log reports 80 successful negative controls across nine scripts (5+10+10+12+10+8+7+9+9), two complementary positive SHACL controls and eight successful SHACL profile validations (four explicit and four after OWL-RL closure). These are counts of test executions, not necessarily distinct requirements. No OWL-RL diagnostics were reported in the tested reasoning runs. The JSON records script outcomes and timing, not individual assertion results; the finer counts come from the supplied console log.

The SHACL run reused the existing `NoPreciseLocationShape` and three experimental profiles. The inferred validation used the pinned SOSA/SSN 2023 modules, SAREF, PROV-O and OAKE. Negative SHACL mutations were evaluated on the explicit graph only. Assembly of the first five graphs yielded 338 triples without duplicate occurrences and preserved RDF graph isomorphism after serialisation.

## 7. Ontology reuse and OAKE coverage

| Layer | Contribution and qualification |
|---|---|
| OAKE v0.1.4 | Core loaded in reasoning tests; no core modification. The case graphs do not directly assert native OAKE terms. Compatibility in these tests is not native coverage. |
| SOSA/SSN | Systems, sensors, platforms, properties and features of interest; 2023 working-draft vocabulary tested against a pinned repository snapshot. |
| PROV-O | Entity, specialisation, derivation and generation timestamps; documentary provenance. |
| SAREF | Sensor descriptions and observable properties, tested with and without its schema in T14.3. |
| OWL-Time / XSD | Temporal vocabulary and typed date/month literals; approximate month additionally uses an experimental relation. |
| DCMI Terms / Schema.org | Source, identifier, format, software and product descriptions. |
| Experimental application vocabulary | Station identity, configuration records, state links, software installation and control roles, product status and digests, evidence links and review status. |

The synthetic configuration and station experiments are documented in [semantic-modelling-review.md](semantic-modelling-review.md). The D-2023-OAKE synthetic model demonstrated reuse of `oake:validDuring`, but no such interval is asserted for Chelmsford because the evidence does not establish its bounds. The station identity tests favoured separating station identity from physical platform as a candidate, not a normative decision. The compatibility entailment involving deployment/platform relations is documented in [deployment-entailment-2023.md](deployment-entailment-2023.md) and [upstream issue #596](https://github.com/w3c/sdw-sosa-ssn/issues/596); it remains an open semantic question.

## 8. Limitations and unresolved questions

- One station and one nightly response cannot establish generality across astronomical observing systems.
- Operator statements have not yet been approved as a complete RDF representation. Documentary provenance is not triple-level attribution or independent factual verification.
- No individual exposure, environmental reading, media byte, exact downtime, complete configuration validity interval or deployment count was verified.
- OWL-RL and SHACL results are bounded by the selected corpus, profiles and test assertions; they do not prove full OWL consistency or completeness.
- Privacy screening covers selected RDF, inventory and coverage documentation; external resources, raw JSON and media require separate review. No guarantee against indirect location disclosure is made.
- The SOSA/SSN snapshot is pinned but its exact equivalence to the published working draft and reference-corpus redistribution conditions require confirmation. External schema semantics and experimental term choices require further review.
- A clean Git archive does not contain ignored reference ontology bytes or the original JSON sample. Exact offline reproduction requires these inputs; the public endpoint may now return a different revision.

## 9. Recommendations for OAKE v0.2.0

Prioritise a comparative coverage and gap analysis before introducing native terms. Evaluate persistent station identity separately from platform identity, configuration records separately from system states, and temporal validity only where evidence supports it. Review software lineage and runtime relations against existing vocabularies before creating new properties. Preserve documentary evidence and review status in a reusable application profile; distinguish publisher-reported checksums from independently verified ones. Generalise SHACL targets only after testing additional stations and incomplete descriptions. Retain the existing core until the audit recommendations have been reviewed. These are candidate directions, not approved changes.

## 10. Reproducibility

Recorded environment: Python 3.13.5, RDFLib 7.5.0, OWL-RL 7.1.4 and pySHACL 0.30.1. The source snapshot is commit `8bbd314`; the regression was run immediately before committing the runner. From the repository root, with the original local inputs restored:

```powershell
python docs/audits/allsky/run_chelmsford_regression.py --json chelmsford-regression.json
```

The runner executes ten scripts and exports per-script results, dependency versions and timing. See `reference-ontologies/manifest.json` and `reference-ontologies/sosa-ssn-2023/manifest.json` for pinned inputs and the adjacent download/verification scripts. The original J1 sample belongs in `nightly-source/2026-12-29.json` (ignored by Git). Its expected SHA-256 is `bc5af296abf4063da9aa6e7b5fc7b4ad84b62f2daac1d47c8ad0b5f0150ad72c`. Do not substitute a newer response and call it the same experiment. The supplied regression JSON is execution evidence, not a substitute for the original inputs.

## 11. Acknowledgements and references

Trevor Nicholls is acknowledged for the detailed operator statements and follow-up information that made this case study possible. This acknowledgement does not imply endorsement or approval of the model. The OAKE audit is tracked in [issue #167](https://github.com/astrosemantics/oake/issues/167). Vocabulary references include [SOSA/SSN working draft, 4 December 2026](https://www.w3.org/TR/2026/WD-vocab-ssn-2023-20261204/), [PROV-O](https://www.w3.org/TR/prov-o/), [OWL-Time](https://www.w3.org/TR/owl-time/), [SHACL](https://www.w3.org/TR/shacl/), [SAREF](https://saref.etsi.org/), [DCMI Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) and [Schema.org](https://schema.org/). These references identify vocabularies used or considered; they do not constitute a completed normative review.

**Release gate:** factual review by the operator, manual privacy review and explicit publication approval are required before public release.


## T14.7 — Documentary extension (1 January 2027)

Pending operator review. W1 is the About page text supplied by the audit author; W2 is the supplied dashboard screenshots dated 1 January 2027. Neither is an independently retrieved snapshot. Inventory CS-093–CS-109 records these additions separately from the tested baseline.

| Requirement | Candidate representation | Status |
|---|---|---|
| Two map listings, one station | OAKE `ObservingNetwork` and `NetworkParticipation`, subject to checking whether listings qualify as participation | Candidate; not asserted |
| Map compatibility contribution | PROV-O activity and software derivation | Candidate; no commit identified |
| Removable holder and radiation shield | Physical composition and protective function | Candidate |
| Daylight inhibition and dusk ramp | Control procedure; distinguish command from measured power | Candidate |
| Mast under development | Planned infrastructure distinct from existing equipment | Candidate |
| Website and freshness | Service lifecycle, DCAT/DQV exploratory | Candidate |
| Plot coverage and sample counts | Quality metadata with explicit metric definition | Candidate; not completeness |

The previous 565-triple, six-graph baseline and 10/10 regression result remain unchanged. No new RDF or tests are claimed. The 12-year description is approximate; the mast project is not identified with the current mast. No private screenshots, exact coordinates or raw media are included.
