# Chelmsford Skies — semantic coverage audit

**Issue #167 | 2026-12-31 | Draft for review, not approved for publication**

Baseline: `oake-main(20261231-084631).zip`, `ontology/oake.ttl` declares 0.1.4 (1,676 parsed triples; four native OWL classes and eleven native object properties). This is an application-pattern audit, not a claim that external vocabulary terms are native OAKE terms. Core unchanged. Operator review pending.

## Evidence and scope

[Inventory](chelmsford-skies-inventory.csv) retains CS-001 through CS-051 and adds CS-052 through CS-092.
The 63 operator statements and 17 sample findings have direct source links. Twelve P0 entries remain open or unverified. Exclude P0 from factual exports.

| Code | Source | Scope |
|---|---|---|
| P1 | [Operator, 2026-12-29 23:38:20 UTC](https://github.com/AllskyTeam/allsky/discussions/5828#discussioncomment-20889032) | Station, history, equipment and privacy |
| P2 | [Operator, 2026-12-31 11:01:58 UTC](https://github.com/AllskyTeam/allsky/discussions/5828#discussioncomment-20945517) | Follow-up on faults, sensors, cadence, software and access |
| P3 | [Operator, 2026-12-18 23:07:34 UTC](https://github.com/AllskyTeam/allsky/discussions/5828#discussioncomment-20529443) | Same system and place, new mast |
| J1 | [Nightly JSON, day_date 2026-12-29](https://chelmsfordskies.co.uk/api/nightly/night/2026-12-29) | One response inspected on 2026-12-31, HTTP 200, application/json |
| P0 | No sufficient source | Open questions and leads only |

P2 qualifies the failure reported in P1. Mk I kept imaging with failed dew control and a cracked dome. The operator reported no significant interruption. Neither gap-free acquisition nor image quality follows. Public visibility began with the Mk II era, well after observing began.

## Architectural decision under review

Keep one station identifier and one continuing observing system in the pilot. Preserve the operator's two continuity claims separately without asserting equality or formal inequality between the station and system. Keep two camera records and two configuration descriptions. A new mast is documented. The same place is reported at operator precision. Do not reconstruct a location from links or publish anything more specific than Chelmsford, Essex, UK.

The synthetic D fixture with two system identifiers is a contrast case. For Chelmsford, test both configurations against one system identifier. E3 allows the physical host to change independently. E2 also resolved the six synthetic queries. Their results do not establish which entity should bear validity, whether a new deployment occurred or whether a native OAKE class is needed.

In T13.2e the full reference corpus also returned platforms through sosa:deployedSystem. T13.2f isolated this behaviour in a six-triple example. See [local analysis](deployment-entailment-2023.md) and [upstream question #596](https://github.com/w3c/sdw-sosa-ssn/issues/596). Compare asserted and entailed answers separately. The reduced module set is a diagnostic control. No change to external axioms is proposed here.

## J1 sample audit

The response describes published products. It contains no individual environmental readings or per-image exposure log. Its URL may return a later revision. No media or private database contents were retrieved. No access or redistribution rights are inferred.

- Resource `nightly_latest`, schema 1, revision 179, base revision 178, generated 2026-12-30T07:36:46Z. The camera key `main` is local to the source.
- Response SHA-256 `bc5af296abf4063da9aa6e7b5fc7b4ad84b62f2daac1d47c8ad0b5f0150ad72c`. This fingerprints the bytes inspected, without archiving them.
- Coverage of kind `recorded_key` spans 2026-12-29T07:24:24Z to 2026-12-30T07:24:23Z. The field `closed_utc` reports 2026-12-29T08:29:25Z. Do not use it as the final exposure time. The summary has `late_rows=true`. The relation between these fields is unresolved.
- Six products report `available` and revision 1. They include a keogram, panorama still and video, star trail, timelapse and timelapse still. The seventh, `star_trail_timelapse`, reports `not_produced` with reason `not_in_scope`. This does not indicate a station outage.
- The panorama still's `derived_from` matches the panorama video's reported SHA-256. Test this as a provenance link after checking the publisher's conventions. The still and video poster share a digest but have different roles. Video playback at 25 fps cannot establish the acquisition interval.

## Preliminary coverage matrix (retained for traceability)

Status: R = reusable repository pattern, not necessarily normative; P = partial or requires profile work; U = unsupported by current evidence. No status implies external semantic validation.

| Requirement | CQ | Repository evidence / candidate representation | Status | Decision / acceptance test |
|---|---|---|---|---|
| Persistent station | 32,36,37 | T13.2e E2/E3, CS-001, CS-041, CS-052–054 | P | One station across a mast change. Preserve system continuity independently. |
| Operator responsibility | 8,12 | `docs/audits/v0.2.0-modelling-decisions.md` lot 1; PROV association | P | Distinguish operator, developer and observer; verify relation and role semantics. |
| Successive configurations | 37 | `examples/phase-b-systems.ttl`: `prov:specializationOf`, `dct:hasPart`; older `allsky-configurations.ttl` uses provisional `saref:consistsOf` | P | Prefer testing phase B pattern; define state versus documentary record explicitly; do not attach all historical parts to timeless station. |
| Physical assemblies and cameras | 11,37 | `examples/phase-b-systems.ttl`, `docs/instrument-modelling.md`: `sosa:Sensor`, `schema:ProductModel`, `schema:model` | R | Distinct camera instances/models; distinguish assembly from station. Lens identity unresolved. |
| Deployment history | 13,36 | `examples/allsky-deployments.ttl`, documentary graph; `sosa:Deployment`, `sosa:deployedSystem` | P | Replacement is not automatically a new deployment; qualify actual installation context; do not infer platform or site continuity. |
| Public location | 7,13,30 | Documentary graph: `geo:Feature`, `dct:spatial`, `schema:AdministrativeArea` | R | Public locality only; distinguish site, locality and platform. |
| Approximate dates and milestone | 34–37 | `docs/temporal-conventions.md`, documentary `dct:temporal`, optional `time:Interval` | P | Preserve approximate February 2015, exact full-time milestone 2015-06-25, October 2026 month; no midnight or fabricated bounds. |
| Failure and replacement | 14,36,37 | CS-016–017, CS-055–058 | P | Keep component faults, acquisition and downtime separate. |
| Software product, release, instance | 37 | `examples/phase-b-systems.ttl`, `docs/software-modelling.md` | P | EZPlanetary, Blue Iris, INDI-AllSky fork and Debian distinct; do not require known release for deployed software. |
| Fork and SDK workaround | 37,39 | `docs/software-modelling.md` §§6,9,11 | P | Separate product lineage, repository lineage and dependency; assess PROV derivation and CodeMeta/DOAP only against official definitions. |
| Hardware and execution environment | 37 | `docs/software-modelling.md` §§5–6; Schema.org product pattern | P | Link actual computer and OS to deployed instance; distinguish actual use from compatibility. |
| Control and integration | 15,32,37 | `docs/software-modelling.md` §7; candidate SOSA/SSN, SAREF | P | Distinguish controller, actuator, protocol, platform, control activity and observation; MQTT is not a sensor. |
| Environmental measurements | 5–10,15 | CS-061–067, examples/phase-c-observations.ttl | P | Separate air, housing, observatory and Netatmo. Rain detection and rainfall are different. No sample readings in J1. |
| Data and services | 38 | CS-074–092 | P | Resolve individual product status, revision and media role. Licence and retention guarantees remain unknown. |
| Derived products | 10,38,39 | `docs/provenance-pilot.md`, PROV generation/usage | P | Distinguish raw image, processing activity and derived timelapse; no invented processing execution. |
| Documentary evidence | 39,44 | Documentary graph, `docs/provenance-pilot.md`, lot 5 | P | Each claim or homogeneous claim group must resolve to source; distinguish source date, ingestion date and fact validity. |
| Operational status / cadence | 9,14,15 | CS-055–058, CS-069–073 | P | Approximate day/night intervals of 15/17 seconds. Preserve local database times and published UTC separately. |

## Critical architectural findings

1. **Station identity is not instrument identity.** CQ36 currently asks about a given instrument, whereas Trevor confirms continuity of a station despite hardware replacement. Test both queries separately. A camera history must not silently become station history. Mk I and Mk II are operator labels for successive assemblies/configurations; decide whether both physical assembly and configuration-state resources are justified. Never assert `owl:sameAs` between them.
2. **Configuration semantics need convergence.** The older fixture uses provisional `saref:consistsOf`; phase B uses `prov:specializationOf` and `dct:hasPart`. A documentary record about a system is not automatically a specialization of the physical system. Evaluate a state entity versus a description of that state, including domain/range and inference consequences. Do not adopt either as normative yet.
3. **Real evidence is less precise than synthetic fixtures.** `queries/phase-b-history.rq` requires platform, `prov:atLocation` and `time:hasTime`; the documentary graph uses `dct:spatial` and `dct:temporal`. `queries/phase-b-configuration.rq` requires a model, instance, release, product and two timestamp boundaries. Trevor's real record cannot reliably satisfy those mandatory joins. Introduce a documentary discovery query profile with optional fields and separate exact-date query semantics; do not fabricate data to satisfy fixtures. Existing half-open interval convention remains valid for precise bounded intervals only.
4. **Provenance is not just a source link on the station.** Use claim records or explicitly scoped named graphs with provenance; graph attribution alone does not establish statement-level provenance. Evaluate PROV semantics and query traceability before selecting the pattern. Preserve contradictory or revised claims without overwriting history.
5. **Privacy is a publication profile, not a universal ontology restriction.** `shapes/allsky-documentary.ttl` prohibits four coordinate predicates globally in the loaded graph and targets a specific Kersaint site. Adapt to a scoped public export; check indirect disclosure through literals, links and documents. Do not prohibit coordinates in professional use cases generally.
6. **Software requirements are already documented, not yet resolved.** The fork, custom controller, SDK and execution environment make a strong real-world test of the existing software specification. Assess reuse before proposing native terms.

## Original validation plan (historical)

| Test | Expected outcome |
|---|---|
| T1 Station identity | One station, two historical configurations; two camera models; no inferred lens continuity. |
| T2 Temporal discovery | Both configurations discoverable with original precision; exact boundary query may return unknown, not inactive. |
| T3 Milestones | Initial operation and full-time use remain distinct; failure date absent. |
| T4 Software | Find the fork despite missing release and commit. Separate runtime and compatibility. |
| T5 Provenance | Each inventory claim resolves to evidence; unverified leads excluded from factual graph. |
| T6 Privacy | No exact coordinates or indirect disclosure in public export; no global restriction on other graphs. |
| T7 Observations | Separate nominal cadence and playback fps. Preserve UTC and local time scope. Missing products do not imply downtime. |
| T8 Cross-system | Same discovery profile works for Kersaint-Plabennec, Chelmsford and TESS-W where evidence permits. |
| T9 Negative tests | Missing end is not ongoing; station is not camera; capability is not execution; public URL is not licence. |

These were the original proposed acceptance tests. The T14 results below supersede the pending SHACL status; the original T1–T9 identifiers are not equivalent to T14 test identifiers. Cross-system validation remains pending.

## Original decision gates (historical)

- **Before RDF:** retain comment permalinks and verify any additional sources; reconcile operator answers; agree on configuration/deployment identity and public scope.
- **Before #168 changes:** demonstrate query gaps with real and synthetic fixtures, review external terms and versions, run SHACL and regression tests, compare with TESS-W. Track decisions with existing CQ identifiers; add new CQ only if justified (software lineage and control are candidates).
- **Before publication:** operator review, privacy check, source permissions and maintainer approval. No ontology change recommended solely from this preliminary audit.


## Consolidated coverage after T14 (2026-12-31)

Baseline: audit commit `8bbd314`; core OAKE 0.1.4 unchanged. This section supersedes preliminary status assessments above where T14 supplies evidence. Categories are non-exclusive: NATIVE = explicit core term; REUSE = external vocabulary used; EXPERIMENTAL = local pilot term; PARTIAL = only part of requirement demonstrated; GAP = requirement not yet represented by a validated pattern. GAP does not establish that no external vocabulary exists. External term usage is not normative certification. CQ numbers above are inherited candidate mappings, not verified query coverage.

| Requirement | Actual RDF terms / pattern | Coverage | Test | Remaining decision or limitation |
|---|---|---|---|---|
| Persistent station | `ex:ObservingStation`, `ex:atStation` | EXPERIMENTAL | T14.1, 6a, 6d–e | Compare E2/E3 across stations; no native class decision. |
| Continuing system and cameras | `sosa:System`, `sosa:Sensor`, `ex:describesSystem`, `ex:recordsCamera` | REUSE + EXPERIMENTAL | T14.1 | One continuing system in documentary role; cameras can also infer as systems. |
| Configuration versus state | `ex:ConfigurationRecord`, `ex:SystemState`, `ex:describesState`, `prov:specializationOf` | REUSE + EXPERIMENTAL | T14.1–2, 6d–e | Evaluate state semantics and generic configuration application separately. |
| Physical support | `sosa:Platform`, `ex:recordsSupport` | REUSE + EXPERIMENTAL | T14.1, 6e | Mk I support unknown; no deployment count inferred. |
| Deployment history | No explicit deployment events in identity/history pilot | PARTIAL / GAP | T14.1–2 | Need actual deployment evidence; upstream compatibility entailment #596 remains open. |
| Public locality | Documentary inventory and publication constraints | PARTIAL | T14.6c–e | No precise coordinates; locality is not a validated spatial RDF pattern in this case. |
| Temporal milestones | `time:hasTime`, `time:Instant`, `time:inXSDDate`, `time:inXSDgYearMonth`, `ex:approximateMonth` | REUSE + EXPERIMENTAL | T14.2 | Approximation distinct from precision; exact validity and downtime unknown. |
| Validity interval | `oake:validDuring` tested in synthetic D-2023-OAKE, not asserted in Chelmsford graphs | NATIVE (synthetic only) / PARTIAL | T13.1 and 2023 revalidation | Carrier and bounds unresolved; do not fabricate intervals. |
| Faults and transition | `ex:DewControlFailure`, `ex:CrackedDome`, `ex:NoSignificantInterruptionReported`, `ex:reportedFault` | EXPERIMENTAL / PARTIAL | T14.2 | Reported continuity is not gap-free operation or quality assurance. |
| Sensor capabilities | `sosa:Sensor`, `saref:Sensor`, `sosa:observes`, `saref:observes`, `saref:hasModel` | REUSE | T14.3 | Four reported roles; no serial numbers or actual measurements validated. |
| Environmental context | `sosa:Property`, `sosa:FeatureOfInterest`, `sosa:isPropertyOf`, `sosa:forProperty`, `ex:reportedContext` | REUSE + EXPERIMENTAL | T14.3 | Six sensor property links and two separate weather properties; rain presence differs from rainfall. |
| Software product and instance | `schema:SoftwareApplication`, `prov:Entity`, `ex:SoftwareInstance`, `ex:instanceOf`, `ex:usesSoftware` | REUSE + EXPERIMENTAL | T14.4 | Release, commit and installation identity not established. |
| Fork and code | `prov:wasDerivedFrom`, `schema:SoftwareSourceCode`, `schema:codeRepository`, `dct:hasPart`, `ex:sourceCode` | REUSE + EXPERIMENTAL | T14.4 | Reported product lineage, not verified Git ancestry or build provenance. |
| Runtime and control | `schema:Product`, `schema:ProductModel`, `schema:OperatingSystem`, `ex:runsOn`, `ex:actualOS`, `ex:automaticControl` | REUSE + EXPERIMENTAL | T14.4 | Actual runtime reported; no process execution trace. |
| Telemetry | `ex:ControllerGroup`, `ex:MessageBroker`, `ex:Protocol`, `ex:publishesTo`, `ex:usesProtocol` | EXPERIMENTAL | T14.4 | Controller count, board assignment and protocol semantics need further review. |
| Time conventions and cadence | `ex:timeConvention`; cadence retained in inventory | EXPERIMENTAL / PARTIAL | T14.4–5 | Local database time versus published UTC; no per-exposure cadence validation. |
| Nightly product availability | `ex:productEntry`, `ex:product`, `ex:status`, `ex:revision`, `prov:Entity`, `prov:generatedAtTime` | REUSE + EXPERIMENTAL | T14.5, 6d–e | Six available, one not produced; not an outage indicator. |
| Media roles and digests | `dct:format`, `ex:mediaRole`, `ex:reportedSha256`, `ex:reportedSourceDigest` | REUSE + EXPERIMENTAL | T14.5, 6e | Eight roles, six reported digests, four source matches; media bytes not verified. |
| Product derivation | `prov:wasDerivedFrom` for report/response; reported source digest for media | REUSE / PARTIAL | T14.5 | No invented processing activities or verified media derivation. |
| Documentary provenance | `ex:evidenceRecord`, `dct:identifier`, `prov:wasDerivedFrom`, `ex:reviewStatus` | REUSE + EXPERIMENTAL | T14.6b, 6d–e | Claim-group links, not individual triple attribution; operator review pending. |
| Operator responsibility | Source statements and documentary links | PARTIAL / GAP | T14.6b | No validated operational agent/activity/role model; source authorship is not operational responsibility. |
| Individual observations | No individual exposure or environmental observation instances | GAP (evidence/test scope) | T14.3, 5 | Obtain suitable evidence before evaluating observation/result patterns. |
| Publication privacy | Existing `NoPreciseLocationShape` and local screening | REUSE (repository constraint) / PARTIAL | T14.6c–e | Manual review and approval required; no anonymity guarantee. |

### Regression evidence

The supplied regression JSON records 10/10 scripts passing in 21.487 s on 2026-12-31 (Python 3.13.5, RDFLib 7.5.0, OWL-RL 7.1.4, pySHACL 0.30.1). The accompanying console output reports 338 base triples, 227 provenance-overlay triples, 92 inventory rows, eight SHACL passes and 80 negative controls across the ten scripts, plus two positive SHACL controls. These are bounded test results, not a proof of global OWL consistency or completeness. The JSON is a run record, not a source-data snapshot. See [case study](chelmsford-skies-case-study.md) and `run_chelmsford_regression.py`.

### Updated decision gates

- Before changing OAKE: compare with other Allsky cases and TESS-W; verify external term semantics and versions; separate reusable patterns from source-specific fields; resolve validity carrier and deployment semantics. No local `ex:` term is approved for promotion by this matrix.
- Before publication: operator factual review, manual privacy review including indirect disclosure, permissions and maintainer approval. Raw JSON and reference ontology bytes are not included in the Git archive; full reproduction requires the matching local inputs and pinned reference corpus.
- Before claiming CQ coverage: execute actual CQ queries against the relevant graphs, with explicit versus inferred answers and unknown-data behaviour documented.


## T14.7 — Documentary extension (1 January 2027; historical proposal)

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

The previous 565-triple, six-graph baseline and 10/10 regression result remain unchanged. No new RDF or tests were claimed at this proposal stage. The following consolidated matrix supersedes these candidate statuses. The 12-year description is approximate; the mast project is not identified with the current mast. No private screenshots, exact coordinates or raw media are included.


## Consolidated extension coverage after T14.7e.6 (1 January 2027)

This matrix complements the 23 baseline requirements above and supersedes the historical T14.7 candidate table. Categories retain their earlier non-exclusive meanings. NATIVE denotes actual use of a core OAKE term here, not approval of the interpretation or of a new core term. W1 and W2 remain supplied documentary evidence, pending operator review.

| Requirement | Actual RDF terms / pattern | Coverage | Test | Remaining decision or limitation |
|---|---|---|---|---|
| Two public map listings | `oake:ObservingNetwork`, `oake:NetworkParticipation`, `oake:participatingEntity`, `oake:inObservingNetwork` | NATIVE | T14.7b, e.3–4, e.6 | One station, two listings; map-as-network interpretation provisional; no formal membership or participation dates asserted. |
| Map support contribution | `prov:Activity`, `prov:wasAssociatedWith`, `ex:reportedCollaborator`, `ex:concernsSoftware`, `ex:concernsNetwork` | REUSE + EXPERIMENTAL | T14.7c, e.3, e.6 | Reported contribution, not verified commit history or general operational responsibility. |
| Observatory infrastructure | `sosa:Platform`, `ex:reportedInfrastructure` | REUSE + EXPERIMENTAL | T14.7c, e.6 | Observatory role documented; hosting and deployment relations not inferred from the report. |
| Mechanical holder and radiation shield | `ex:MechanicalComponent`, `ex:recordsComponent`, `ex:reportedProtection` | EXPERIMENTAL | T14.7c, e.6 | Mechanical composition and protective function need cross-case evaluation. |
| Planned mast | `prov:Entity`, `ex:PlannedInfrastructureRecord`, `ex:reportedProject`, `ex:reportedStatus` | REUSE + EXPERIMENTAL | T14.7c, e.4, e.6 | Project is not an installed platform; relationship to existing mast unresolved. |
| Dew control policy | `prov:Plan`, `sosa:Procedure`, `ex:ControlRule`, `ex:reportedControlPolicy`, `ex:hasReportedRule` | REUSE + EXPERIMENTAL | T14.7c, e.4, e.6 | Daylight inhibition and dusk ramp reported; no executed actuation, threshold or measured electrical power asserted. |
| Nightly metadata access | `dcat:Dataset`, `dcat:Distribution`, `dcat:DataService`, `dcat:distribution`, `dcat:accessURL`, `dcat:accessService`, `dcat:endpointURL`, `dcat:servesDataset` | REUSE | T14.7d, e.2–4, e.6 | Documentary mapping of one dated JSON endpoint; general API contract, licence and availability guarantees unknown. |
| Website and freshness | `prov:Entity`, `ex:reportedFreshnessScope` | REUSE + EXPERIMENTAL / PARTIAL | T14.7d, e.6 | Separate freshness scopes reported; no validated service uptime or freshness time series. |
| Plotted time coverage | `dqv:Metric`, `dqv:QualityMeasurement`, `dqv:computedOn`, `dqv:isMeasurementOf`, `dqv:value`, `prov:wasDerivedFrom` | REUSE | T14.7d, e.2–4, e.6 | Three distinct reported values of 99 percentage points; calculation method unverified; not observation completeness. |
| Sample and frame counts | `ex:reportedSampleCount`, `ex:reportedFrameCount`, `ex:reportedMoonModeCount`, `ex:reportedExcludedCount` | EXPERIMENTAL / PARTIAL | T14.7d, e.6 | Dashboard summaries only; raw series and frame-level data not retrieved. |
| Extended documentary provenance | `ex:evidenceRecord`, `dct:identifier`, `prov:wasDerivedFrom`, `ex:evidenceStatus`, `ex:reviewStatus` | REUSE + EXPERIMENTAL | T14.7e.5a, e.6 | 29 new evidence links; supplied website excerpt and screenshots distinguished; no triple-level attribution or independent source verification. |
| Extended publication privacy | Existing privacy shape and enriched documentary screening | REUSE (repository constraint) / PARTIAL | T14.7e.5b, e.6 | No media metadata, Git history or external URL inspection; manual review and operator approval required. |

### Final regression evidence

The 1 January 2027 enriched regression report records 19/19 passing tests in 107.305 s. Ten RDF files contain 800 distinct explicit triples (706 before the final 96-triple overlay, with two shared triples). The inventory contains 109 entries. The P2 reference corpus contains 10,621 triples; combined explicit graph: 11,421; combined OWL-RL closure: 29,788; diagnostics: zero. Five SHACL profiles pass on both the explicit and P2 graphs (10 checks). The historical 565-triple baseline remains separately tested.

P2 includes the pinned SOSA/SSN 2023 snapshot, OAKE, PROV-O, SAREF, DCTERMS, OWL-Time, DCAT, SKOS and DQV. The earlier differential experiment on 706 triples also evaluated Data Cube and RDFS as additional control profiles. Inferred Data Cube observation typing must not be interpreted as astronomical observation evidence. The report records reference SHA-256 digests and software versions; see `run_chelmsford_enriched_regression.py` and the [case study](chelmsford-skies-case-study.md).

### Interpretation and remaining gates

- Native network terms are now explicitly exercised on real documentary data; native `oake:validDuring` remains a synthetic-only result in this audit.
- The 12 extension rows complement rather than replace the 23 baseline rows; overlapping requirements are intentional. No percentage of ontology coverage or executed CQ coverage is claimed.
- DCAT/DQV reuse is technically exercised under bounded OWL-RL and SHACL tests, not certified against every normative requirement. The experimental namespace is not approved for promotion.
- Cross-case comparison, normative review, actual observation/deployment evidence and CQ execution remain necessary before final v0.2.0 decisions.
- Operator factual validation, manual privacy review and publication permission remain pending. No global OWL-DL consistency, completeness or anonymity guarantee is claimed.
