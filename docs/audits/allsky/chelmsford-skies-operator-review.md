# Chelmsford Skies — internal validation record

**Date:** 1 January 2027

**Status:** Pending operator review; not approved for publication.

## Purpose and review method

This internal record supports issue #167 and the operator-facing illustrated PDF. It replaces the item-by-item questionnaire. Trevor has already supplied substantial information; no repeated inventory or technical ontology assessment is requested. The PDF and accompanying message should invite corrections to the representation, comments on its interpretation and explicit publication permission. These are separate decisions.

## Documentary basis and factual review

The inventory (`chelmsford-skies-inventory.csv`, 109 entries) remains the detailed evidence register. Operator statements, the sampled nightly API response (J1), the supplied About page excerpt (W1) and dashboard screenshots (W2) must remain distinguishable. Website excerpts and screenshots are not independently reverified here. The following is an internal traceability summary, not a questionnaire.

| Domain | Representation to communicate | Evidence / qualification |
|---|---|---|
| Identity | Chelmsford Skies, Chelmsford, Essex, UK; one continuing station and observing system across Mk I and Mk II | CS-001, CS-002, CS-052–054; project identifiers are not operator-assigned identifiers |
| History | Approximate start February 2015; full-time use by 25 June 2015; Mk II in October 2026 | CS-005–007, CS-013–017, CS-055–059, CS-104; no exact handover, downtime or deployment count inferred |
| Instrumentation | QHY5L-II monochrome to colour, fisheye optics, enclosure and dew control | CS-008–009, CS-018–022, CS-060; no inference that the physical lens was retained |
| Environment | Outdoor and enclosure temperature/humidity, rain detection, pressure; separate Netatmo weather station | CS-061–065, CS-100; capabilities, not verified readings; rain detection differs from rainfall amount |
| Software | EZPlanetary/Blue Iris to INDI-AllSky fork, Debian 13 host, custom exposure/gain control, ESP32/MQTT/Home Assistant | CS-010–012, CS-023–030, CS-066–073; deployed revision unspecified |
| Networks | Listings on INDI-AllSky Map and AllskyTeam Map; contribution to map support | CS-094–096; listings reported by website; network participation is a modelling interpretation, not formal membership |
| Infrastructure and control | Roll-off-roof observatory, removable holder, radiation shield, existing mast and separate mast project; daylight/dusk heater policy | CS-093, CS-097–101; planned infrastructure is not installed infrastructure; command is not measured power or an actuation record |
| Products and services | Live imagery, nightly products, website and example API metadata | CS-031–035, CS-074–092, CS-102; sample-specific status and checksums, no media verification |
| Quality | Three reported 99% plotted-time coverage indicators; separate freshness indicators and nightly frame counts | CS-105–109; screenshot-specific, not overall observational completeness or system availability |
| Privacy | Approximate public location only | CS-103 and operator statements; publication permission remains pending |

## Semantic interpretation and technical evidence

The operator-facing PDF should distinguish native OAKE network participation terms (`oake:ObservingNetwork`, `oake:NetworkParticipation`) from reused vocabulary (SOSA/SSN, PROV-O, SAREF, OWL-Time, DCTERMS, DCAT, DQV and other terms actually used in the relevant graph) and experimental station/state/configuration or documentary terms. OWL-Time is part of the reference corpus; its presence alone does not establish explicit use in the case graph. The diagram must be checked against the actual RDF before delivery. No new core terms are approved by this audit.

The consolidated regression on 1 January 2027 reports 800 distinct explicit triples across ten RDF files, 19/19 tests, 10/10 final SHACL checks and zero OWL-RL diagnostics under the selected P2 profile (29,788 combined closure triples). The coverage matrix contains 35 requirements; this is not a percentage of ontology coverage. See `chelmsford-skies-case-study.md`, `chelmsford-skies-coverage.md`, `semantic-gap-analysis.md` and `run_chelmsford_enriched_regression.py`. These checks do not certify factual correctness, observational quality, OWL-DL consistency or privacy.

## Residual uncertainties — no additional questions required

Retain unknown exact validity dates, downtime, deployment count, earlier host details, deployed software revision and physical lens continuity. The sampled API's `derived_from` checksum match and closure/late-row semantics (CS-080–083, CS-092) remain limited interpretations; do not require clarification for the brochure or infer final exposure time. Corrections volunteered by the operator can be incorporated later.

## Publication scope and decision record

The proposed scope is the corrected textual case study, structured RDF example, evidence inventory and technical validation material in the public OAKE repository. Intended geography is Chelmsford, Essex, UK only. Proposed attribution and links include the operator's name, public discussion, website, mast documentation, AstroBin profile, software fork and selected API metadata with source attribution. Public links may permit indirect identification. No raw API response, private information or media redistribution is proposed; separate rights clearance is needed for any photographs or other third-party content. No licence is presumed.

| Decision | Status | Evidence of decision |
|---|---|---|
| Factual representation accepted or corrected | Pending | Operator response not yet received |
| Semantic interpretation understandable and acceptable | Pending | Operator response not yet received |
| Attribution, links, metadata and publication scope authorised | Pending | Explicit permission not yet received |
| Manual privacy and rights review | Pending | Review of final material, Git history, media metadata and external link leakage required |
| PDF/documentation/RDF cross-check | Completed for review draft | T14.7f.6 review record; operator acceptance pending |

Record the date, response reference, scope, conditions and affected inventory IDs when a decision or correction arrives. Update affected RDF, documents and tests as necessary; re-run relevant validation and offer revised material for review. Silence is not approval. Keep the existing RDF review status pending until the relevant decision is documented. No push before the publication gate is satisfied.
