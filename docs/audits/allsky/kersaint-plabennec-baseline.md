# Kersaint-Plabennec — baseline assessment (K01)

Issue #167 — 1 January 2027. Experimental audit; no core ontology changes.

## Initial graph

The existing documentary graph contains 101 triples, 29 subjects, 18 predicates and 63 objects. It describes one Allsky system, three deployment records (indoor trials, window trials and permanent installation), equipment, software, adapter fabrication, co-location with TESS-W and a reported operational outage. Station identity, configuration states and structured temporal validity remain to be assessed. Approximate dates and unconfirmed diagnoses must remain qualified.

## Methodology

Python 3.13.5, RDFLib 7.5.0, owlrl 7.1.4 and pySHACL 0.30.1 (available, not used for this baseline). OWL-RL closure was computed separately for reference and combined graphs. Imports were not fetched. The pinned SOSA/SSN 2023 snapshot contains 12 modules and 1,993 unique triples. Its aggregate SHA-256 (concatenated sorted module hex digests) is `4e0f4c2933fb5732198de7946c2ebb2cc5e99db1af5cc1a3fef4423bb8945d43`. OAKE SHA-256: `9b05d9dc749dad6b6997863f8c7847b53eb2ca98518166321380128a1c1118dd`.

Complementary reference files were hash-verified by the extended test: PROV-O (1,146 triples), SAREF (1,746), DCTERMS (700), OWL-Time (1,296). SOSA/SSN 2017 was excluded. The 2023 snapshot is a pinned development corpus, not a claim of exact equivalence to the published Working Draft.

## K01.2 — differential baseline

Script: `test_kersaint_baseline.py`, commit `1033c84`.

| Profile | OAKE | Deprecated modules | Reference closure | Combined closure | Delta | New named local types | Relations |
|---|---|---|---:|---:|---:|---:|---:|
| P1 | yes | yes | 7470 | 7778 | 308 | 28 | 15 |
| P2 | yes | no | 6757 | 7027 | 270 | 23 | 6 |
| P3 | no | yes | 4306 | 4603 | 297 | 13 | 15 |
| P4 | no | no | 3594 | 3853 | 259 | 8 | 6 |

All four profiles passed the bounded regression checks. Three explicit deployedSystem links were retained, with zero additional links, zero non-reflexive local sameAs and zero reported diagnostics. Deprecated modules added the same 14 named local statements (five types, nine relations) with or without OAKE. OAKE added 15 generic owl:Thing typings in either comparison. No additional named local business relation was observed from OAKE in this baseline. The diagnostic module ablation is not an official SOSA/SSN edition. The graph lacks explicit deployedOnPlatform links; the result does not invalidate upstream issue #596.

## K01.3 — complementary vocabularies

Script: `test_kersaint_extended_baseline.py`, commit `3d514bd`.

| Profile | Addition to P1 | Reference closure | Combined closure | Delta | New named local types | Relations | Additional statements vs P1 |
|---|---|---:|---:|---:|---:|---:|---:|
| P1 | none | 7470 | 7778 | 308 | 28 | 15 | 0 |
| P5 | PROV-O | 10317 | 10794 | 477 | 35 | 49 | 41 |
| P6 | SAREF | 12810 | 13118 | 308 | 28 | 15 | 0 |
| P7 | DCTERMS | 9214 | 9562 | 348 | 29 | 42 | 28 |
| P8 | OWL-Time | 10535 | 10843 | 308 | 28 | 15 | 0 |
| P9 | all four | 20597 | 21114 | 517 | 36 | 76 | 69 |

P1 reproduced K01.2. All six profiles passed; no additional deployedSystem links, non-reflexive local sameAs, unresolved declared imports or reported diagnostics were observed. P9's named local inference set equalled the union of individual profiles, with zero differences in either direction. PROV-O adds inverse generation and influence relations and agent/entity typings. DCTERMS adds broader documentary, coverage and relation statements. SAREF and OWL-Time produced no additional statements in the measured projection; this is not evidence that these vocabularies are unnecessary.

## Recommendations for K02–K04

- Consolidate evidence and distinguish confirmed facts from unknowns.
- Evaluate independent station identity, persistent system, physical state and configuration record using the Chelmsford experimental patterns.
- Distinguish trial deployments, permanent deployment and operational status; do not infer precise dates or uninterrupted operation.
- Evaluate SAREF for physical composition and OWL-Time for qualified temporal representation; retain documentary evidence separately from physical events.
- Preserve distinct Allsky and TESS-W equipment and evaluate shared-site relations without conflating their identities.

## Privacy and publication gate

The operator authorises public location only at municipality level: Kersaint-Plabennec, Finistère, France (Brittany may also be stated). Do not publish precise coordinates, addresses, submunicipal names or identifiers, or precise site altitude. Use a neutral site identifier in future models. Review existing graph identifiers, linked datasets, raw logs, source metadata, images and Git history before any push or publication. Do not publish raw baseline logs. The original graph is retained unchanged for the local experiment; this does not authorise its publication. Previously published copies, if any, require separate review. Automated checks supplement rather than replace manual review.

## Limitations

Results are reported from operator-executed logs, not independently rerun here. Counts of named local assertions exclude anonymous nodes and literal-valued relations; closure totals include schema statements. The delta is combined closure size minus reference closure size, not a count of newly inferred instance facts. Zero diagnostics is not a proof of OWL-DL consistency, factual completeness or privacy. No normative verification of all reference axioms or competency-question coverage is claimed. K01 is experimentally complete; publication remains gated by privacy review.
