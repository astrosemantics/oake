# Lot 5E — Competency question coverage review

Baseline: repository archive `oake-main_202612111758.zip` (commit `79ec650`) plus `oake-lot5d-consolidated.zip` and the new local tests in this lot. The 50 stable CQ identifiers and titles are taken from `competency-questions.md`.

This is an evidence review, not a claim of full ontology validation. T = selected acceptance scenario tested successfully; P = partial evidence or narrower test; N = not demonstrated. T does not imply exhaustive source coverage, real-world validation or OWL entailment. Some acceptance fixtures are explicitly synthetic. A missing match is not proof of absence. Existing tests and new tests were inspected; test execution results are recorded separately.

| Status | Count |
|---|---:|
| T — tested scenario | 16 |
| P — partial | 21 |
| N — not demonstrated | 13 |

| CQ | Title | Status | Evidence / gap |
|---|---|---|---|
| CQ1 | Participation in an activity | P | Participation records and PROV activities; activity-specific agent query not tested. |
| CQ2 | Location of an activity | P | Deployment place is tested; arbitrary activity location is not. |
| CQ3 | Time of an activity | P | Observation resultTime and intervals tested, not arbitrary activity time. |
| CQ4 | Context of an activity | N | No combined agent-place-time acceptance test. |
| CQ5 | Target of an observation | T | test_cq5_explicit_target; sky brightness and sky temperature target the sky, ambient temperature targets the air. A graph copy tests the missing-target case. |
| CQ6 | Instrument used for an observation | T | test_cq6_9_10_22_23_observation; sensor identifier checked. |
| CQ7 | Observing site | P | test_named_graph_join_cq13_30_32 tests deployment place; observation-to-deployment temporal selection not tested. |
| CQ8 | Agent responsible for an observation | N | Responsible agent for observation not queried. |
| CQ9 | Time of an observation | P | test_cq6_9_10_22_23_observation checks resultTime; phenomenon/execution time and timezone not established. |
| CQ10 | Result of an observation | T | test_cq6_9_10_22_23_observation checks numerical result and unit. |
| CQ11 | Type of instrument | T | test_device_kind_path and test_four_models check TESS type and model classification. |
| CQ12 | Operator of an instrument | N | Instrument operator distinct from software maintainer; no operator query test. |
| CQ13 | Location of an instrument | T | test_named_graph_join_cq13_30_32 and instrument-deployment-at-date.rq identify site. |
| CQ14 | Operational status of an instrument | N | No dated operational-status acceptance test. |
| CQ15 | Capabilities of an instrument | P | saref:observes in TESS example; test_alignment_queries checks observed properties, not all capabilities. |
| CQ16 | Type of organisation | P | org:Organization and actor types in fixtures; no organisation type query. |
| CQ17 | Activities of an organisation | P | test_participation_roles_and_evidence checks network participation, not activities generally. |
| CQ18 | Location of an organisation | N | Organisation location not tested. |
| CQ19 | Relationships between organisations | P | test_project_catalogue checks project/network links; organisation-to-organisation relations not tested. |
| CQ20 | Resources operated by an organisation | N | No documented operation relation query. |
| CQ21 | Night-sky measurement | P | Measurement timestamp and site available separately; no observation-at-place-and-time acceptance test. |
| CQ22 | Instrument used for a night-sky measurement | T | test_cq6_9_10_22_23_observation checks TESS photometer. |
| CQ23 | Result of a night-sky measurement | T | test_cq6_9_10_22_23_observation checks 21.05 and unit. |
| CQ24 | Dark-sky recognition of a place | T | test_municipal_history_and_rating and test_territorial_distinction_is_not_certification. |
| CQ25 | Awarding organisation | T | test_programme_and_awarding_authority checks synthetic awarder distinct from administrator. |
| CQ26 | Validity period of a recognition | T | test_award_validity_and_history checks synthetic bounded periods, including unknown dates. |
| CQ27 | Criteria for a recognition | N | CCCEV criteria and evidence mapping not tested. |
| CQ28 | Resources associated with an organisation | P | Allsky project and software links tested; organisation-resource query absent. |
| CQ29 | Organisations associated with a place | N | Organisation-to-place relation not tested. |
| CQ30 | Resources located at a place | T | test_named_graph_join_cq13_30_32 identifies shared place for both instruments. |
| CQ31 | Participation in a network | T | test_participation_roles_and_evidence and test_participation_dates; synthetic records only. |
| CQ32 | Ecosystem around an entity | P | test_named_graph_join_cq13_30_32 and test_installed_software_link test selected relationships, not general neighbourhood. |
| CQ33 | Astronomical ecosystem within a territory | N | No spatial area query returning diverse astronomical entities. |
| CQ34 | Astronomical ecosystem at a given time | P | Synthetic dates tested for awards and participation; no general historical ecosystem query. |
| CQ35 | Astronomical ecosystem in space and time | P | Location and temporal queries separately tested, not combined area/time coverage. |
| CQ36 | Instrument deployment history | P | instrument-deployment-at-date.rq tested for one date, but complete deployment history not asserted. |
| CQ37 | Instrument configuration | T | instrument-configuration.rq returns a dated camera/lens configuration. |
| CQ38 | Associated data and services | P | test_reference_urls, test_project_catalogue and test_installed_software_link; instrument-to-data-service access query incomplete. |
| CQ39 | Information provenance | P | test_provenance verifies sources, not statement-specific update times. |
| CQ40 | Actor discovery across sources | P | test_participation_roles_and_evidence checks synthetic sources; cross-directory actor discovery not tested. |
| CQ41 | Actor identity reconciliation | N | test_no_identity_assertions_in_pilots guards against unsupported identity; positive reconciliation and same-name negative test absent. |
| CQ42 | Actor roles and affiliations across networks | P | Synthetic role/period tests exist, but cross-network actor affiliations and distinct role types incomplete. |
| CQ43 | Cross-community collaboration | N | No documented collaborative activity/contributions query; shared site is not collaboration. |
| CQ44 | Source coverage and discrepancies | N | Source-specific discrepancies and missing-versus-conflicting data not tested. |
| CQ45 | Recognition programme creation | T | test_programme_and_awarding_authority checks synthetic creation year only. |
| CQ46 | Recognition programmes and authorities | P | test_programme_and_awarding_authority checks roles; recognition-type-to-authority query incomplete. |
| CQ47 | Recognition at a date | T | test_award_validity_and_history; synthetic bounded validity at date. |
| CQ48 | Recognition history | T | test_award_validity_and_history, test_municipal_history_and_rating, test_loss_report and test_extent_history. |
| CQ49 | Recognition evidence | P | test_provenance and source links tested; retrieval dates not queried. |
| CQ50 | Instruments in recognised territories | N | No spatial containment plus overlapping validity test. GFZ geometries and sourced historical periods not yet integrated. |

## Release priorities

1. Keep Allsky and TESS-W / STARS4ALL as primary pilots. Add observation-to-site/time and operator/source tests; do not infer missing dates or affiliations.
2. Test actor identity reconciliation, documented contributions and contradictory statements using separate source records. Do not equate name matching or a shared location with identity or collaboration.
3. Keep the Dark Sky pilot limited; GFZ DOI 10.5880/GFZ.1.4.2024.005 offers approximate June 2024 boundaries, not complete authoritative historical validity. CQ50 requires both geometrical containment and overlapping supported deployment/award intervals.
4. FRIPON and wider actor/territory coverage remain incremental work; do not renumber CQs or make all 50 mandatory for the first experimental release without an explicit scope decision.
5. The named-graph test is an offline join, not a remote federated SPARQL endpoint test.
