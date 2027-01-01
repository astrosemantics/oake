# Semantic gap analysis — Allsky audit #167

**Status:** Draft — architectural recommendations, not approved for implementation.
**Date:** 2027-01-01. **Baseline:** OAKE 0.1.4; enriched regression commit `48ce985`; scientific report `5b26a3e`; coverage update `08fdcaa`.

## 1. Scope and decision method

This analysis consolidates the Chelmsford Skies case and the synthetic configuration experiments. It distinguishes a missing native OAKE term from a missing reusable semantic pattern, missing source evidence, and missing validation. None of these alone warrants extending the ontology. The current core remains unchanged. KEEP means retain a demonstrated pattern; REUSE means investigate or retain external vocabulary; REVISE means reconsider an existing pattern; EXTEND means evaluate a candidate extension, not approve it; DEFER means insufficient evidence. Priorities below are proposed engineering priorities, not adopted roadmap commitments.

Evidence: [case study](chelmsford-skies-case-study.md), [coverage matrix](chelmsford-skies-coverage.md), [modelling review](semantic-modelling-review.md), and the fixtures and tests in this directory. The historical regression JSON records 10/10 successful scripts in 21.487 seconds. The enriched regression records 19/19 passing tests in 107.305 seconds (see section 6). Console evidence records 80 negative controls, two positive SHACL controls and eight successful SHACL validations. These are bounded results; neither full OWL consistency nor systematic competency-question coverage has been demonstrated.

## 2. Decision register

| ID | Requirement and evidence | Gap type | Proposed decision | Priority | Acceptance gate |
|---|---|---|---|---|---|
| G01 | Persistent station distinct from platform; T13.2 E2/E3 and T14.1 | Semantic pattern | EXTEND candidate / REUSE | High | Compare station continuity, relocation, shared mounts and distinct stations across independent cases; review SOSA Asset/Platform and facility vocabularies. |
| G02 | Continuing system, physical components, documentary configurations and states; T10, T14.1–2 | Semantic pattern | REVISE / EXTEND candidate | High | Compare D and C with real replacement, alternative, unapplied and restored configurations; distinguish state from document. |
| G03 | Deployment compatibility entailment; T13.2 minimal witness | External semantics | REUSE / DEFER affected decision | High | Resolve or explicitly document upstream issue #596; rerun pinned full and non-deprecated profiles. |
| G04 | Validity and temporal precision; T13.1, 2023 revalidation, T14.2 | Applicability / evidence | KEEP / REUSE | High | Establish validity carrier; distinguish approximate date, precision and unknown bounds; do not infer uninterrupted operation. |
| G05 | Sensor roles, properties and environmental context; T14.3 | Partial evidence | REUSE | Medium | Test actual observations/results and compare TESS-W; separate rain presence from rainfall and external from enclosure conditions. |
| G06 | Software lineage, installation, runtime and telemetry; T14.4 | Semantic pattern / evidence | REUSE / EXTEND candidate | Medium | Compare Schema.org, PROV-O, DOAP, CodeMeta and relevant SAREF terms; verify semantics and test independent software stacks. |
| G07 | Nightly products, media roles, availability and reported digests; T14.5 | Semantic pattern / evidence | REUSE / EXTEND candidate | Medium | Compare other product APIs; distinguish product, distribution, revision, digest and actual processing activity. |
| G08 | Documentary evidence and review; T14.6b | Semantic pattern | REUSE / EXTEND candidate | Medium | Evaluate PROV-O evidence patterns and claim granularity; preserve pending operator review. |
| G09 | Public locality and privacy; T14.6c–e | Publication policy / evidence | KEEP / REVISE profile | Medium | Scope constraints to public exports; manually review indirect disclosure and obtain approval. |
| G10 | Experimental SHACL profiles; T14.6d–e | Validation portability | REVISE | Medium | Test independent station graphs, target selection and incomplete data; avoid case-specific identifiers in generic shapes. |
| G11 | Actual deployment events, individual exposures and measurements, operational agent roles | Missing evidence / validation | DEFER | Medium | Obtain suitable evidence and run explicit CQ queries before proposing native terms. |
| G12 | CQ coverage and reference reproducibility | Validation / infrastructure | KEEP / REVISE | High | Execute existing CQ queries, document unknown answers, verify reference versions and redistribution conditions. |

## 3. Architectural analysis

### G01–G02 — Identity, state and configuration

The operator reports continuity of both station and system across Mk I and Mk II. T14.1 models one continuing system in a documentary role, not a universal cardinality constraint on `sosa:System`: cameras can also infer as systems. T13.2 compared direct Platform modelling (E1), a station subclass of Platform (E2), and an independent station (E3). E2 and E3 returned unique expected candidates in six of six synthetic scenarios, compared with two of six for E1; continuity was supplied by fixtures, not inferred from geography. E3 is a useful candidate, not proof that a station can never be a platform. Test multiple systems per station, multiple stations sharing infrastructure, relocation and closure/reopening before promoting `ex:ObservingStation` or `ex:atStation`.

The hybrid D pattern separates a physical system, its state (`prov:specializationOf`) and a configuration record (`ex:describesState`). T10 favoured D qualitatively: three distinct additional terms for the selected scenarios versus four for A/C and five for B; these are not total vocabulary sizes. D is not a universal winner. A configuration can be prepared, reused or published without describing an actual state. A failed application need not generate a new state. Investigate PROV Activity, qualified usage and roles before introducing application-specific terms. Do not equate documentary component records with physical composition or hosting. Review SAREF composition and SOSA system relations separately. Preserve the distinction between instrument model and individual equipment.

### G03–G04 — Deployment and time

The target is SOSA/SSN 2023, Working Draft of 4 December 2026, with a pinned repository snapshot (exact published-draft equivalence unverified). Explicit migration of D to SOSA terms preserved the selected named closure in the experiment. However, the six-triple witness in [deployment entailment](deployment-entailment-2023.md) shows that deprecated compatibility axioms can entail `sosa:deployedSystem` for a platform. Do not treat this as confirmed intended semantics or silently remove compatibility axioms from the reference corpus. Track [upstream #596](https://github.com/w3c/sdw-sosa-ssn/issues/596); distinguish full and reduced profiles. No explicit deployment count is established for Chelmsford.

Retain `oake:validDuring` as a native candidate: synthetic D-2023-OAKE revalidation inferred six `time:hasTime` links with no unexpected named non-reflexive identity or diagnostics. It was not asserted in the real case. Decide whether validity belongs to a state, configuration applicability or another entity before defining tighter constraints. Use OWL-Time for milestones; preserve month precision and approximation separately. Unknown end does not mean ongoing; reported continuity does not establish exact uptime. Avoid inventing interval boundaries.

### G05–G07 — Instrumentation, software and products

T14.3 demonstrates reported capabilities with SOSA/SSN and SAREF (four sensor roles, six property links and two separate weather properties). This is not validation of individual observations. Retain external vocabulary where adequate; assess actual observation/result data before adding terms.

T14.4 distinguishes software product, source code, installed instance, execution host, operating system, controller, protocol and broker. `prov:wasDerivedFrom` records reported lineage, not verified Git ancestry. Missing release or commit must not prevent discovery. Compare DOAP/CodeMeta and existing software modelling documentation before adopting `ex:SoftwareInstance`, `ex:instanceOf`, `ex:runsOn`, `ex:actualOS`, `ex:publishesTo` or related terms. Separate compatibility from actual execution and protocol from service instance. Normative external term review remains pending.

T14.5 represents six available products and one not produced, eight media roles, six reported hashes and four reported source matches. The JSON snapshot hash was checked; media bytes and individual exposures were not. Product absence is not an outage. Evaluate existing PROV-O, DCTERMS and distribution/checksum vocabularies (e.g. DCAT/SPDX candidates) before promoting `ex:status`, `ex:mediaRole`, `ex:reportedSha256` or `ex:reportedSourceDigest`. Distinguish source-reported digest from verified digest and avoid inventing processing activities. Validate cross-software discovery before defining a common product taxonomy.

### G08–G10 — Provenance, privacy and validation

The 227-triple provenance overlay links evidence records to sources and review status. It supports documentary traceability, not attribution of each triple or verification of all source claims. Evaluate PROV-O entities, derivation and qualified relations; consider statement-level attribution only if a concrete query requires it. Source authorship is not necessarily operational responsibility. Keep factual operator review separate from semantic validation.

Privacy belongs to a publication profile, not a universal restriction on astronomical data. Reuse the existing coordinate constraint in the scoped public graph and supplement it with manual review. Automated screening does not guarantee anonymity or cover external media and indirect disclosure. Do not publish before operator approval and permission review.

The three experimental SHACL profiles and existing privacy constraint passed on explicit and OWL-RL graphs. Nine negative and two positive SHACL controls passed on the explicit graph. Generalize only after testing other stations, including multiple systems and missing optional information. Check that target nodes are actually selected and that inference does not mask missing asserted evidence. Preserve separate generic, Allsky and case-specific constraints.

## 4. Proposed sequencing for v0.2.0

| Gate | Work | Exit evidence |
|---|---|---|
| A — case acceptance | Operator review, source locators, manual privacy and permissions | Reviewed factual inventory and approved public scope |
| B — comparative modelling | Kersaint-Plabennec, other Allsky stacks and TESS-W where evidence permits | Cross-case matrix, explicit/inferred CQ results and negative controls |
| C — semantic review | External definitions, reference versions, upstream deployment issue, alternatives | Documented KEEP/REUSE/REVISE/EXTEND/DEFER decisions with rationale |
| D — implementation proposal | Minimal native terms only where justified; migration of examples and shapes | Reviewed change proposal, compatibility analysis and regression plan |
| E — release validation | Run core and case regressions, FAIR checks and documentation updates | Maintainer-approved release evidence |

G01–G04 and G12 should be addressed first because they affect identity, temporal discovery and the interpretation of downstream results. G05–G10 can proceed as comparative patterns without committing native terms. G11 remains evidence-dependent. No new class or property is approved by this analysis.

## 5. Reproducibility and unresolved limitations

Run `python docs/audits/allsky/run_chelmsford_regression.py` from the repository root with the matching local reference corpora and source JSON. The Git archive excludes ignored reference Turtle files and raw JSON. The supplied run used Python 3.13.5, RDFLib 7.5.0, OWL-RL 7.1.4 and pySHACL 0.30.1. Reference manifests pin hashes; exact published-draft equivalence and redistribution conditions remain open. No new execution or external normative verification was performed for this analysis.

The case is a single operator-reported installation with one nightly API sample. Results do not establish universal Allsky coverage, full OWL-DL consistency, complete CQ coverage, verified media integrity or guaranteed confidentiality. Operator approval remains pending. Keep the audit branch local until publication gates are satisfied.


## 6. T14.7 — Consolidated extension (1 January 2027)

Pending operator review. W1 is the About page text supplied by the audit author; W2 is the supplied dashboard screenshots dated 1 January 2027. Neither is an independently retrieved snapshot. Inventory CS-093–CS-109 records these additions separately from the tested baseline.

The historical 565-triple baseline remains separately tested. The extension adds native network participation, infrastructure and control descriptions, data services and quality metadata, and complementary provenance. The final union contains 800 distinct explicit triples across ten files and 109 inventory entries. The coverage matrix now documents 35 overlapping requirements, not a percentage of ontology coverage.

| ID | Requirement and evidence | Gap type | Proposed decision | Priority | Acceptance gate |
|---|---|---|---|---|---|
| G13 | Native network participation; T14.7b | Applicability | KEEP / REVISE interpretation | P2 | Compare map listing, formal membership and observing-network participation across cases; do not infer dates or membership. |
| G14 | Infrastructure, mechanical components and planned mast; T14.7c | Semantic pattern | REUSE / EXTEND candidate | P3 | Distinguish hosting, composition, protection and planned assets; compare existing SAREF/SOSA patterns and independent installations. |
| G15 | Control policy and rules; T14.7c | Semantic pattern / evidence | REUSE / EXTEND candidate | P3 | Compare PROV Plan and SOSA Procedure with SAREF functions; distinguish intended rules, executed actuation and measured power. |
| G16 | Dataset, distribution, API and website; T14.7d, e.2–6 | External reuse / evidence | REUSE | P3 | Compare service endpoints, dataset identity, licence and availability across software stacks; verify normative DCAT semantics. |
| G17 | Plot coverage, freshness and counts; T14.7d, e.2–6 | Metric semantics / evidence | REUSE / DEFER unsupported claims | P3 | Define metric calculation, time window, denominator and missingness; compare raw series where permitted. |
| G18 | Enriched evidence, privacy and validation; T14.7e.4–6 | Validation portability / publication | KEEP / REVISE profile | P2 | Test independent cases and missing optional information; obtain factual review and manually inspect publication scope. |

### Network participation and infrastructure

T14.7b explicitly exercises `oake:ObservingNetwork`, `oake:NetworkParticipation`, `oake:participatingEntity` and `oake:inObservingNetwork`. Retain the native pattern for comparative testing; the interpretation of two public map listings as networks remains provisional. No formal membership or participation dates are asserted. The reported software contribution is represented using PROV-O and experimental relations, not verified commit ancestry. T14.7c distinguishes an existing observatory platform from a planned mast record. Mechanical components and protective functions are experimental descriptions, not evidence that every component is a SAREF device. A reported dew-control policy uses `prov:Plan` and `sosa:Procedure`; daylight inhibition and dusk ramp are not executed actuations. PWM command is not measured electrical power.

### Services and quality

T14.7d explicitly reuses DCAT Dataset, Distribution and DataService for a dated nightly JSON endpoint. A website and its reported freshness scopes are not equivalent to a verified API contract or service uptime. Three distinct DQV QualityMeasurements report 99 percentage points of plotted time coverage for separate series. The calculation method is unverified; this is not observation completeness. Sample and frame counts remain documentary experimental properties. Raw series, licences and availability guarantees are not established.

The differential experiment T14.7e.2 used 706 data triples. P0 (existing reference corpus) yielded 396 inferred local assertions; P1 (+DCAT and SKOS) 411; P2 (+DQV) 431; P3 (+Data Cube) 437; P4 (+RDFS) 462. Each step added assertions without losses in the tested projection, with zero reported non-reflexive identity changes and diagnostics. P2 is the proposed principal validation profile; P3/P4 are additional controls, not rejected standards. Inferred Data Cube observation typing is not evidence of an astronomical observation. Normative review remains necessary; no native DCAT/DQV replacement is justified by these results alone.

### Final regression and provenance

T14.7e.5 adds a 96-triple provenance overlay with two shared triples and 29 new evidence links. W1 and W2 are supplied documentary sources, not independently retrieved snapshots or direct operator confirmations of every claim. The final regression JSON records 19/19 PASS, 107.305 s, P2 reference 10,621 triples, combined explicit 11,421, combined closure 29,788, zero diagnostics and five SHACL profiles passing on both explicit and P2 graphs. These are bounded checks, not full OWL-DL consistency or source verification. Historical and enriched tests remain separate. The privacy screening does not inspect media metadata, Git history or external URL contents.

## 7. Consolidated proposed priorities

The following P1–P4 ordering refines the historical High/Medium register; it is a proposal, not an adopted roadmap. Publication gates apply independently of engineering priority.

| Priority | Decision register | Next evidence |
|---|---|---|
| P1 | G01, G02, G04, G12 | Compare persistent station/system identity and D-2023-OAKE with independent cases; execute existing CQs and verify reference provenance. |
| P2 | G03, G05–G10, G13, G18 | Track upstream #596 (a dependency for deployment semantics); compare instrumentation, software, products, network participation, provenance and portable validation profiles. |
| P3 | G14–G17 | Evaluate infrastructure, control, services and quality reuse before proposing native extensions. |
| P4 | G11 | Obtain actual deployment, exposure and measurement evidence; defer unsupported modelling decisions. |

Apply gates A–E above before implementation. Kersaint-Plabennec comparison is required before generalising Chelmsford findings; TESS-W and other software stacks are additional comparative candidates. P4 defers the dedicated observation experiment, not the execution of existing CQs or recognition of missing evidence. No core change is authorised.

For the final regression use `python docs/audits/allsky/run_chelmsford_enriched_regression.py --json <output-path>` with the matching local reference corpora and source JSON. The supplied report records reference SHA-256 digests and Python 3.13.5, RDFLib 7.5.0, OWL-RL 7.1.4 and pySHACL 0.30.1. The historical command in section 5 remains valid for the historical subset. This documentary consolidation does not rerun tests or verify external normative definitions. Exact draft equivalence, redistribution conditions, systematic CQ coverage, operator review, manual privacy review and publication permission remain open. Keep the audit branch local.
