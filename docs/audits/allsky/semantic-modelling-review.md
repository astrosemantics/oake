# Semantic modelling review — observing system configurations

**OAKE issue #167 · 31 December 2026 · Draft for internal review**

Original T11 baseline: `d135bce1d97fcba1d55e420a61550327306aa697`, branch `audit/167-allsky-case-studies`. No change to the OAKE ontology is proposed for immediate merge. All experimental identifiers use `https://example.org/oake/audit167/`.

## 1. Scope and evidence

The audit evaluates persistent station identity, physical systems, configuration descriptions, system states, deployment, temporal validity and provenance. The Chelmsford Skies inventory and coverage matrix are companion working documents, not validated public data. The fixtures are synthetic, including their dates and locations. Operator confirmation, source verification and privacy review remain prerequisites for publication.

Evidence levels used below: **observed** = executed tests or inspected source; **interpretation** = semantic assessment; **candidate** = proposed change requiring validation. The original T11 archive contained the audit directory only, not the main ontology or external reference files. Subsequent T12–T13 results below are reported from local Windows executions; they were not independently rerun for this update. Functional and structural tests were rerun successfully from the supplied archive; reasoning results are transcribed from the operator's Windows execution logs, not independently rerun here.

## 2. Experimental models

| Model | System link from configuration | Component link from configuration | Interpretation |
|---|---|---|---|
| A | `ex:describesSystem` | `saref:consistsOf` | Direct description with composition ambiguity |
| B | `prov:specializationOf` | `dct:hasPart` | Configuration treated as a particular aspect of a system |
| C | `ex:describesSystem` | `ex:recordsComponent` | Documentary description with local predicates |
| D | `ex:describesState/prov:specializationOf` | `ex:recordsComponent` | Separate documentary and state resources |

D additionally asserts six `ex:SystemState` resources, their temporal associations and two `ex:hasComponentInState` statements. It retains configuration-level `ex:validDuring` for comparison. Physical composition is an architectural proposal, not a fully implemented feature of D. The station, system, state, document and application are distinct roles, not a mandatory linear chain or asserted disjoint classes.

## 3. Reference corpus and reproducibility

The local reference files reported by the operator are listed below. Hashes refer to downloaded bytes, not canonical RDF. The corpus is excluded from Git pending redistribution review.

| File | Source | Parsed triples | SHA-256 |
|---|---|---:|---|
| prov-o.ttl | https://www.w3.org/ns/prov-o.ttl | 1146 | `7D203989F67B38BCA572253942ACC5A1BF24CE3CCFECE16F072DCB4BE2B79A96` |
| saref.ttl | https://saref.etsi.org/core/v3.2.1/saref.ttl | 1746 | `D3D859E57C7A07558A8C674868EB37A5F529636876AC7F4B26C140B2BEDB218A` |
| dcterms.ttl | https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_terms.ttl | 700 | `13DF401072DD7015BF9D75162F3E41C8138075304B7B9CC1AA1E9C16DB976797` |
| sosa.ttl | https://www.w3.org/ns/sosa/sosa.ttl | 345 | `C70B0D1C843C0047E4C98E0A89392E46A05752FF6365BDA7F7F55303905A0392` |
| ssn.ttl | https://www.w3.org/ns/ssn/ssn.ttl | 520 | `184D86189191146E314CC52B1BCEB96FCA11E70AACBC160D71588102A5153EB9` |
| owl-time.ttl | https://www.w3.org/2006/time#2016 (Turtle negotiation) | 1296 | `251BD6970B0D7A5EFA97FF681AFE81A297DF85DEAB3D860FA4F8EEBA72D8F16C` |

Reported metadata: PROV-O Recommendation 2013-04-30; SAREF 3.2.1; OWL-Time version IRI ending `#2016`, modified 2017-04-06; SOSA/SSN 2017 modular corpus. The HTTP fragment is not transmitted to the server. SSN imports SOSA, explicitly loaded by the scripts. No automatic import closure is claimed. The historical corpus is now recorded in a manifest with SHA-256 checks and a verification/download script (commit `023172c`). Local verification passed for all six files; fresh remote retrieval of that corpus has not been tested. Reported environment: Python 3.13, RDFLib 7.5.0, owlrl 7.1.4. Retrieval dates, resolved URLs and redistribution permissions remain to be finalized where missing.

Run from repository root with Python, RDFLib and owlrl installed and the six reference files under `docs/audits/allsky/reference-ontologies/`:

```powershell
python docs/audits/allsky/test_configuration_comparison.py
python docs/audits/allsky/test_configuration_reasoning.py
python docs/audits/allsky/test_configuration_discriminating.py
python docs/audits/allsky/test_configuration_discriminating_reasoning.py
```

## 4. Observed results

| Metric | A | B | C | D |
|---|---:|---:|---:|---:|
| Fixture triples | 103 | 103 | 103 | 129 |
| Functional checks T01–T07 | 17/17 | 17/17 | 17/17 | 17/17 |
| T08 closure size | 14869 | 14906 | 14870 | 14980 |
| T08 delta (excluding input and reference closure) | 242 | 279 | 243 | 327 |
| Local inferred triples | 181 | 218 | 182 | 266 |
| Named types (excluding owl:Thing) | 6 | 10 | 6 | 10 |
| Named relations (excluding type and sameAs) | 26 | 36 | 26 | 32 |
| Local inferred triples involving blank nodes | 94 | 118 | 94 | 154 |
| New named non-reflexive sameAs / diagnostics | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| T10 structural checks | 6/6 | 6/6 | 6/6 | 6/6 |
| T10 targeted reasoning checks | 6/6 | 6/6 | 6/6 | 6/6 |

Reference union: 5690 unique triples; closure 14524; zero reported diagnostics. T08 named counts use the script's local filter and exclude blank nodes. The number of entailments is not a quality score. B infers `prov:alternateOf` between configurations and systems; D infers it between states and systems. Both infer `prov:Entity` for four physical systems. The latter is not itself an error.

T01–T04 cover station/system/configuration retrieval, lens changes, sampling changes and distinct RDF identifiers. T05a–f cover selected temporal queries, unknown end, month precision, gap and overlap. T06 covers revision/source links. T07a–f remove selected assertions; software and geometry are synthetic additions before removal. Distinct identifiers do not establish OWL inequality. Half-open intervals are a query convention, not an OWL-Time entailment. Missing end does not imply infinity.

### T10 scenario costs

| Scenario | A | B | C | D |
|---|---:|---:|---:|---:|
| a — never deployed | 3 | 3 | 3 | 3 |
| b — alternatives | 6 | 6 | 6 | 6 |
| c — restoration | 8 | 8 | 8 | 8 |
| d — documentary correction | 7 | 7 | 7 | 4 |
| e — multisystem | 4 | 4 | 4 | 4 |
| f — independent publication | 9 | 9 | 9 | 9 |
| Sum of independent additions | 37 | 37 | 37 | 34 |
| Distinct flagged extension terms | 4 | 5 | 4 | 3 |

All 24 reasoning probes reported zero new diagnostics, zero selected identity assimilations and zero flags. These are independent scenario deltas, not the size of one merged graph. Extension counts are manually flagged by the probe implementation, not a complete vocabulary inventory. A/C reuse `describesSystem` for candidates, which does not explicitly express intended applicability; B/D add `intendedFor`. All add `ConfigurationApplication` and `appliedTo` for restoration; A/B/C add `SystemState` and `describesState` for correction. D already has those terms. The correction probe checks a shared state link, not whether all physical facts remain unchanged. The restoration probe checks episode links, not actual restoration, ordering or non-overlap. Candidate and publication checks inspect selected predicates and directions, not every possible entailment. Local terms lack a complete axiomatization; passing these probes cannot establish their future behavior after integration.

## 5. Normative semantic review (T09 — preliminary)

The following decisions are candidates, based on the reported local axioms and earlier conceptual review. Full normative text, version-specific axioms and constraints have not been independently checked in this review.

| Term / standard | Candidate decision | Rationale and outstanding check |
|---|---|---|
| PROV Entity | KEEP | Physical and information entities may both be entities; do not infer equivalence. |
| PROV specializationOf / alternateOf | REVISE B; KEEP D candidate | Particular aspects of the same thing, not generic document-about-object relation. Check lifetime constraints in PROV-CONSTRAINTS. |
| PROV wasRevisionOf | KEEP candidate | Documentary revision; verify derivation and generation constraints. |
| PROV Activity, used, wasGeneratedBy, wasAssociatedWith | REUSE | Model actual application and responsible agent; generation of a new state only when justified. |
| SOSA System, Deployment, deployedSystem, deployedOnPlatform (2023 target) | KEEP / REUSE | Separate physical system and deployment. T13.0 validates explicit migration of the first three terms in D; deployedOnPlatform was not exercised by that migration. Normative review remains pending. |
| SOSA Sensor, Platform, hosts; SSN hasSubSystem | REUSE | Distinguish sensing, hosting and system composition. Do not equate all parts with subsystems. |
| SAREF consistsOf | REVISE A | Reported no global domain/range, but local allValuesFrom restrictions on FeatureKind and FeatureOfInterest. Lack of Device inference does not justify documentary composition. |
| SAREF Device, Function, hasFunction | REUSE candidate | Complement physical and functional description; verify alignment with SOSA/SSN. |
| OWL-Time Interval, Instant, hasBeginning, hasEnd, inXSDDate, inXSDgYearMonth | KEEP candidate | Preserve precision; month precision is not uncertainty. Check instant representation and exact datatypes. |
| OWL-Time hasTime, intervalMeets, intervalOverlaps | REUSE candidate | Distinguish validity from creation and deployment; assert interval relations only with sufficient evidence. |
| DCTERMS hasPart | REVISE B candidate | Physical or logical inclusion; not automatically a record of a component. |
| DCTERMS subject, relation | REUSE candidate | Broad documentary links; investigate suitable subproperty axioms. |
| DCTERMS identifier, title, description, source, created, modified, conformsTo | KEEP candidate | Documentary metadata; verify ranges and actual conformance before assertion. |

Normative reference locations: [PROV-O](https://www.w3.org/TR/prov-o/), [PROV-DM](https://www.w3.org/TR/prov-dm/), [PROV-CONSTRAINTS](https://www.w3.org/TR/prov-constraints/), [SSN](https://www.w3.org/TR/vocab-ssn/), [SAREF 3.2.1](https://saref.etsi.org/core/v3.2.1/), [OWL-Time](https://www.w3.org/TR/owl-time/), [DCMI Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/). Further review: GeoSPARQL for locality and privacy, DOAP/CodeMeta for software, RDF/SHACL for validation. No equivalence or conformance claim is made by listing these references.

## 6. T11 decision matrix (interpretation, not automated scoring)

| Criterion | Priority | A | B | C | D |
|---|---|---|---|---|---|
| Documentary vs physical semantics | Critical | Ambiguous | Conflated | Explicit document link | Explicit state/document split |
| Identity checks within tested scope | Critical | Pass | Pass | Pass | Pass |
| Normative conformance | Critical | Pending | Pending | Pending | Pending |
| Reuse of standards | High | Candidate | Candidate | Local links | Candidate hybrid |
| Native support for documentary correction | High | Extension | Extension | Extension | Existing state link |
| Explicit candidate applicability | High | Needs review | Extension | Needs review | Extension |
| Structural simplicity | Medium | Lower cost | Lower cost | Lower cost | Higher initial cost |
| Interoperability and maintenance | High | Pending | Pending | Pending | Pending |

Decision: **D (with D-2023 as the current namespace-aligned experimental fixture) is the preferred experimental candidate**, not an accepted ontology design. C remains a useful documentary alternative. A and B require semantic review of their composition and specialization patterns. Do not choose by entailment count or test count alone.

## 7. Recommendations for OAKE v0.2.0

1. Preserve persistent station identity independently of replaceable systems and deployment episodes.
2. Separate system state from documentary configuration; allow descriptions without realized states and revisions without physical changes.
3. Evaluate `prov:Activity` with `prov:used` and state generation as a replacement or superclass for `ConfigurationApplication`. Evaluate whether a path through generated state suffices for `appliedTo`; it may not cover unsuccessful or no-change applications.
4. Investigate existing terms for `intendedFor`, `describesState`, `recordsComponent` and `hasComponentInState`. Retain `oake:validDuring` as a tested reuse candidate; repeat its alignment test with the 2023 corpus. Distinguish state validity from document applicability; avoid duplicate temporal assertions without a consistency policy.
5. Keep physical composition and hosting in appropriate SOSA/SSN or SAREF patterns; avoid unqualified historical component aggregation.
6. Use explicit provenance for operator statements, documentary sources, transformations and validation. Keep public locality separate from exact private coordinates.

## 8. Pending validation and closure criteria

- Complete version-specific normative review, including PROV constraints and anonymous restrictions; verify namespace consistency with the actual OAKE ontology.
- T12 loaded OAKE for OWL-RL reasoning; T13.0 repeated the comparison with the 2023 corpus. Complete explicit integration, including relevant shapes, OWL profile checks and SHACL. OWL-RL is not exhaustive OWL-DL consistency checking; absence of entailment is not negation.
- Strengthen T10 with negative controls and deliberately invalid fixtures, explicit intended applicability, unsuccessful/no-change application, temporal ordering, and preservation of physical assertions. Verify that tests fail when the targeted behavior is violated.
- Reference manifests, hashes and verification scripts are in place for both corpora. Finalize retrieval metadata, license/redistribution review and exact published-draft equivalence; do not commit external Turtle files until cleared.
- Obtain operator validation of Chelmsford Skies evidence, verify source locators, and review privacy before public RDF publication. Evaluate additional Allsky/TESS-W cases and professional generalization separately.
- Record final architectural decisions and migration implications for existing examples, competency questions and shapes. Only then consider ontology changes and closure of issue #167.

## 9. Integration and namespace alignment (T12–T13.0)

### 9.1. OAKE integration and temporal property reuse

T12 (commit `da0fd50`) added the 1,676-triple OAKE ontology to the historical reference corpus: 7,358 unique input triples, 17,829 baseline closure triples, zero reported diagnostics. The local inference counts for A/B/C/D remained 181/218/182/266 respectively, with no new named non-reflexive identity or diagnostics. This is a bounded OWL-RL experiment, not a complete integration or consistency proof.

T13.1 (commit `3b1c52b`) replaced six `ex:validDuring` assertions with `oake:validDuring` in a separate D-OAKE fixture. All 85 functional checks across the five fixtures passed. Six `time:hasTime` relations were inferred, and an isolated probe confirmed inference of `time:Interval` from the property range. No new named non-reflexive identity or diagnostics were reported. The total closure increased by five triples while the named relation count increased by six; the exact accounting remains to be checked. The property is a KEEP candidate, pending rerun against the 2023 corpus and a decision on state validity versus documentary applicability.

### 9.2. T13.0 — Reference corpus alignment

OAKE targets the SOSA/SSN 2023 edition, specifically the [Working Draft of 4 December 2026](https://www.w3.org/TR/2026/WD-vocab-ssn-2023-20261204/), as recorded in `docs/semantic-alignments.md`. The 2017 corpus used in T08–T13.1 is therefore retained as historical evidence rather than treated as the target vocabulary. This mismatch is not evidence of an error in OAKE. The namespace policy is consistent with the previously reported SOSA/SSN usage-report exchange (issue #10).

The 2023 reference snapshot is pinned to W3C repository commit `e6f4ed1e0575dcf781c68271760f2bb1f1f60854` (4 December 2026). It contains twelve core Turtle files: two aggregates and ten common, actuation, observation, sampling and deprecated modules. The merged corpus contains 1,993 unique triples, twelve declared ontology IRIs, eleven imported ontology IRIs and no unresolved imports within that corpus. Extensions and external alignments are not loaded. Exact equivalence to the published Working Draft remains unverified.

The separate `reference-ontologies/sosa-ssn-2023/` directory contains `manifest.json`, `generate_manifest.py` and `download_reference_ontologies.py` (commit `9764471`). Local verification and fresh download into an empty temporary directory both passed for all twelve files, including byte hashes, parsed counts and merged count. Turtle files remain ignored by Git. License conditions remain under review.

### 9.3. Differential OWL-RL experiment

The four original fixtures were kept unchanged to isolate the reference-edition effect (commit `d95ad62`). PROV-O, SAREF, DCTERMS and OWL-Time were held constant; the 2017 and 2023 SOSA/SSN corpora were loaded separately.

| Environment | Reference input triples | Baseline closure | Local inferred triples A/B/C/D |
|---|---:|---:|---|
| E1 — 2017 + OAKE | 7358 | 17829 | 181 / 218 / 182 / 266 |
| E2 — 2023 + OAKE | 8535 | 20597 | 320 / 357 / 321 / 405 |
| E3 — 2023 without OAKE | 6869 | 17293 | 320 / 357 / 321 / 405 |

For each model, E1→E2 added 139 local inferred triples, including twelve named types and twenty named relations; no previously selected named types or relations were lost. Added types include `sosa:Asset`, `sosa:System` and `sosa:Deployment`; added relations include `sosa:hasDeployment`, `sosa:systemDeployment`, `sosa:deployedAsset`, `sosa:deployedSystem` and `ssn:deployedAsset`. E3→E2 showed no differences in the selected named inference sets. No new named non-reflexive `owl:sameAs` or reasoner diagnostics were reported. These results do not imply that OAKE has no semantic effects outside the tested fixtures and filter.

### 9.4. Explicit migration of model D

A separate `configuration-model-d-2023.ttl` fixture replaces four occurrences each of `ssn:System`, `ssn:Deployment` and `ssn:deployedSystem` with their SOSA counterparts. The historical D fixture is unchanged. Canonical RDF comparison confirmed 129 triples in each fixture, twelve removed and twelve added. An initial raw set comparison returned 42 differences in each direction because independently parsed blank-node identifiers were not normalized.

| Metric | 2023 without OAKE | 2023 with OAKE |
|---|---:|---:|
| D closure size | 17888 | 21192 |
| D-2023 closure size | 17888 | 21192 |
| Named local closure triples conserved | 243/243 | 243/243 |
| Named local closure triples added / lost | 0 / 0 | 0 / 0 |
| Baseline / new reasoner diagnostics | 0 / 0 | 0 / 0 |
| Named local closure equality | PASS | PASS |

Explicit migration integrity also passed. Unlike the differential inference experiment, this comparison includes asserted and inferred named local triples under the script's filter. The result supports KEEP for the three explicit namespace substitutions and adoption of D-2023 as the current experimental reference. It does not establish full graph equivalence for anonymous entailments, OWL-DL equivalence, or normative conformance. The migration test was executed successfully; its Git commit has not been confirmed in the evidence available for this update.

### 9.5. Reproduction and next steps

From the repository root, with the recorded dependencies installed:

```powershell
python docs/audits/allsky/reference-ontologies/download_reference_ontologies.py
python docs/audits/allsky/reference-ontologies/sosa-ssn-2023/download_reference_ontologies.py
python docs/audits/allsky/test_configuration_oake_reasoning.py
python docs/audits/allsky/test_configuration_oake_alignment.py
python docs/audits/allsky/test_configuration_reference_comparison.py
python docs/audits/allsky/test_configuration_migration_2023.py
```

Keep the historical and target corpora separate. Revalidate T13.1 with the 2023 corpus before finalizing temporal alignment; resume T13.2 on persistent station identity using the target vocabulary. In particular, distinguish a persistent observing station from its hosting platform, replaceable physical systems and deployment episodes. The Chelmsford Skies Mk I/Mk II evidence remains subject to operator validation and privacy review. Subsequent integration must cover software, composition, deployment and SHACL, and document implications for existing competency questions and examples.

**Status:** T01–T07 and T10 targeted checks passed; T08 exploratory reasoning completed; T09 preliminary; T11 provisional; T12 bounded OAKE reasoning completed; T13.0 reference alignment and explicit D migration passed within the tested scope; T13.1 passed with the historical corpus and awaits target-corpus rerun; T13.2 pending. No ontology change, public release or final architecture approval follows from this document.
