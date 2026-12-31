# Chelmsford Skies — semantic coverage audit

**Issue #167 | 2026-12-31 | Draft for review, not approved for publication**

Baseline: `oake-main(20261231-084631).zip`, `ontology/oake.ttl` declares 0.1.4 (1,676 parsed triples; four native OWL classes and eleven native object properties). This is an application-pattern audit, not a claim that external vocabulary terms are native OAKE terms. No repository files changed.

## Evidence boundary

The companion CSV separates the operator's supplied statement (P1), unknowns and unverified leads (P0). The discussion URL is a source locator supplied by the user; the exact comment permalink and timestamp remain to be captured. Public website and 3D documentation were not independently retrieved in this audit; prior assistant descriptions are leads only. No manufacturer specifications, API availability, or licensing are asserted. The inventory is a working document, not a public RDF dataset. Do not publish exact coordinates, indirect geolocation clues, or private evidence. Obtain operator review before publication.

## Coverage matrix

Status: R = reusable repository pattern, not necessarily normative; P = partial or requires profile work; U = unsupported by current evidence. No status implies external semantic validation.

| Requirement | CQ | Repository evidence / candidate representation | Status | Decision / acceptance test |
|---|---|---|---|---|
| Persistent station | 32,36,37 | `knowledge-graphs/allsky/kersaint-plabennec.ttl`: `sosa:System`, `prov:Entity` | R | One station IRI across Mk I/II; no identity equality with camera, website or assembly. |
| Operator responsibility | 8,12 | `docs/audits/v0.2.0-modelling-decisions.md` lot 1; PROV association | P | Distinguish operator, developer and observer; verify relation and role semantics. |
| Successive configurations | 37 | `examples/phase-b-systems.ttl`: `prov:specializationOf`, `dct:hasPart`; older `allsky-configurations.ttl` uses provisional `saref:consistsOf` | P | Prefer testing phase B pattern; define state versus documentary record explicitly; do not attach all historical parts to timeless station. |
| Physical assemblies and cameras | 11,37 | `examples/phase-b-systems.ttl`, `docs/instrument-modelling.md`: `sosa:Sensor`, `schema:ProductModel`, `schema:model` | R | Distinct camera instances/models; distinguish assembly from station. Lens identity unresolved. |
| Deployment history | 13,36 | `examples/allsky-deployments.ttl`, documentary graph; `sosa:Deployment`, `sosa:deployedSystem` | P | Replacement is not automatically a new deployment; qualify actual installation context; do not infer platform or site continuity. |
| Public location | 7,13,30 | Documentary graph: `geo:Feature`, `dct:spatial`, `schema:AdministrativeArea` | R | Public locality only; distinguish site, locality and platform. |
| Approximate dates and milestone | 34–37 | `docs/temporal-conventions.md`, documentary `dct:temporal`, optional `time:Interval` | P | Preserve approximate February 2015, exact full-time milestone 2015-06-25, October 2026 month; no midnight or fabricated bounds. |
| Failure and replacement | 14,36,37 | `docs/deployment-modelling.md`, lot 6 | P | Distinguish failure event, replacement event, operational status and downtime; no failed component inferred. |
| Software product, release, instance | 37 | `examples/phase-b-systems.ttl`, `docs/software-modelling.md` | P | EZPlanetary, Blue Iris, INDI-AllSky fork and Debian distinct; do not require known release for deployed software. |
| Fork and SDK workaround | 37,39 | `docs/software-modelling.md` §§6,9,11 | P | Separate product lineage, repository lineage and dependency; assess PROV derivation and CodeMeta/DOAP only against official definitions. |
| Hardware and execution environment | 37 | `docs/software-modelling.md` §§5–6; Schema.org product pattern | P | Link actual computer and OS to deployed instance; distinguish actual use from compatibility. |
| Control and integration | 15,32,37 | `docs/software-modelling.md` §7; candidate SOSA/SSN, SAREF | P | Distinguish controller, actuator, protocol, platform, control activity and observation; MQTT is not a sensor. |
| Environmental measurements | 5–10,15 | `examples/phase-c-observations.ttl`, `examples/tess-stars1523.ttl` | R/U | Represent sensor/property/result/unit when evidence exists; internal temperature/humidity reported, no individual readings supplied. |
| Data and services | 38 | `docs/audits/v0.2.0-modelling-decisions.md` lot 7 | P | Website and reported products discoverable; do not assert API, dataset distribution, licence or availability without verification. |
| Derived products | 10,38,39 | `docs/provenance-pilot.md`, PROV generation/usage | P | Distinguish raw image, processing activity and derived timelapse; no invented processing execution. |
| Documentary evidence | 39,44 | Documentary graph, `docs/provenance-pilot.md`, lot 5 | P | Each claim or homogeneous claim group must resolve to source; distinguish source date, ingestion date and fact validity. |
| Operational status / cadence | 9,14,15 | Existing CQ and temporal conventions | U | Unknown downtime, cadence and UTC convention must remain unknown. |

## Critical architectural findings

1. **Station identity is not instrument identity.** CQ36 currently asks about a given instrument, whereas Trevor confirms continuity of a station despite hardware replacement. Test both queries separately. A camera history must not silently become station history. Mk I and Mk II are operator labels for successive assemblies/configurations; decide whether both physical assembly and configuration-state resources are justified. Never assert `owl:sameAs` between them.
2. **Configuration semantics need convergence.** The older fixture uses provisional `saref:consistsOf`; phase B uses `prov:specializationOf` and `dct:hasPart`. A documentary record about a system is not automatically a specialization of the physical system. Evaluate a state entity versus a description of that state, including domain/range and inference consequences. Do not adopt either as normative yet.
3. **Real evidence is less precise than synthetic fixtures.** `queries/phase-b-history.rq` requires platform, `prov:atLocation` and `time:hasTime`; the documentary graph uses `dct:spatial` and `dct:temporal`. `queries/phase-b-configuration.rq` requires a model, instance, release, product and two timestamp boundaries. Trevor's real record cannot reliably satisfy those mandatory joins. Introduce a documentary discovery query profile with optional fields and separate exact-date query semantics; do not fabricate data to satisfy fixtures. Existing half-open interval convention remains valid for precise bounded intervals only.
4. **Provenance is not just a source link on the station.** Use claim records or explicitly scoped named graphs with provenance; graph attribution alone does not establish statement-level provenance. Evaluate PROV semantics and query traceability before selecting the pattern. Preserve contradictory or revised claims without overwriting history.
5. **Privacy is a publication profile, not a universal ontology restriction.** `shapes/allsky-documentary.ttl` prohibits four coordinate predicates globally in the loaded graph and targets a specific Kersaint site. Adapt to a scoped public export; check indirect disclosure through literals, links and documents. Do not prohibit coordinates in professional use cases generally.
6. **Software requirements are already documented, not yet resolved.** The fork, custom controller, SDK and execution environment make a strong real-world test of the existing software specification. Assess reuse before proposing native terms.

## Validation plan before a model decision

| Test | Expected outcome |
|---|---|
| T1 Station identity | One station, two historical configurations; two camera models; no inferred lens continuity. |
| T2 Temporal discovery | Both configurations discoverable with original precision; exact boundary query may return unknown, not inactive. |
| T3 Milestones | Initial operation and full-time use remain distinct; failure date absent. |
| T4 Software | Fork discoverable without a repository or release; actual OS distinct from supported OS. |
| T5 Provenance | Each inventory claim resolves to evidence; unverified leads excluded from factual graph. |
| T6 Privacy | No exact coordinates or indirect disclosure in public export; no global restriction on other graphs. |
| T7 Observations | No invented measurements, timestamps, cadence or API. |
| T8 Cross-system | Same discovery profile works for Kersaint-Plabennec, Chelmsford and TESS-W where evidence permits. |
| T9 Negative tests | Missing end is not ongoing; station is not camera; capability is not execution; public URL is not licence. |

These are proposed acceptance tests, not executed tests. The baseline ontology parsed successfully using RDFLib. SHACL execution was not performed (pyshacl unavailable in the runtime); existing shapes and queries were inspected, not certified. Official external vocabulary definitions and versions have not yet been revalidated.

## Decision gates

- **Before RDF:** verify source comment permalink and public documentation; reconcile operator answers; agree on configuration/deployment identity and public scope.
- **Before #168 changes:** demonstrate query gaps with real and synthetic fixtures, review external terms and versions, run SHACL and regression tests, compare with TESS-W. Track decisions with existing CQ identifiers; add new CQ only if justified (software lineage and control are candidates).
- **Before publication:** operator review, privacy check, source permissions and maintainer approval. No ontology change recommended solely from this preliminary audit.
