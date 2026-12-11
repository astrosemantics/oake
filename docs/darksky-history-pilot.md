# OAKE — Dark-sky recognition and temporal history pilot

Status: non-normative term review for v0.1.0, 2026-12-11. No TBox changes.

## Source strategy

Use the two ANPCEN cumulative map editions as historical snapshots, not as award validity intervals. Obtain and preserve their underlying exports if available, together with the original metadata, retrieval timestamp and licence. The 2017–2019 and 2019–2025 labels designate map coverage, not the dates of each award. Reconcile results against the three separate official announcements:

| Edition | Announcement | French communes labelled in edition | Territorial distinctions | Source |
|---|---|---:|---:|---|
| 2017 | 2018-03-20 | 374 | Not yet the later territorial distinction scheme | [Press release](https://www.anpcen.fr/docs/20180319183014_3y2r1f_doc225.pdf) |
| 2019–2020 | 2021-05-27 | 364 | 4 | [Press release](https://www.anpcen.fr/docs/20210526212126_5zymnz_doc303.pdf) |
| 2024–2025 | 2025-09-30 | 759 | 13 | [Press release](https://www.anpcen.fr/docs/20250930195518_868rr8_doc327.pdf) |

Map references: [2017–2019](https://umap.openstreetmap.fr/fr/map/anpcen-vve-2017-2019_1060242), [2019–2025](https://umap.openstreetmap.fr/fr/map/anpcen-vve-2019-2025_1288216). The underlying map datasets have not been obtained; the second map did not load in the web tool, but its link appears on the [official 2025 results page](https://www.anpcen.fr/?id_actudetail=267&id_rub=19&id_ss_rub=127). The announcements report 722 and 1062 French communes with valid labels at the respective 2021 and 2025 announcement snapshots; these totals are not the edition counts. The 2025 report also lists 160 removals. Do not infer removal from absence in a later map. The older ANPCEN map page describes four-year validity for 2019–2020, whereas the dated 2021 results specify five years. Preserve the source statements and prioritise the dated results, not inferred dates of expiry for individual records.

For international designations, use the [official DarkSky catalogue](https://darksky.org/what-we-do/international-dark-sky-places/all-places/) and dated announcements as authority. The [Zenodo snapshot, DOI 10.5281/zenodo.23625002](https://doi.org/10.5281/zenodo.23625002), by Athena Anthea (24 October 2026, CC BY 4.0), is a useful secondary source for seeding and cross-checking: its notice describes 277 DarkSky and 113 Starlight designations. CSV/JSON records have not been downloaded or independently checked in this pilot. VIIRS mean radiance around coordinates is not a measurement of ground-based zenith sky brightness or the entire certified area. Keep observation method, unit and spatial support explicit. Assess upstream data rights and credit dataset and official sources separately. Use official identifiers and reconcile French municipalities with dated INSEE COG codes; a postcode alone is not a unique identifier. Do not claim a particular mapping until it is verified.

## Real cases encoded in two alternative RDF graphs

| Case | Earlier evidence | Later evidence |
|---|---|---|
| Salperwick | 2 stars, edition 2017, report p. 14 | 4 stars, edition 2024–2025, report p. 11 |
| Roquesteron | 3 stars, edition 2019–2020, report p. 13 | 4 stars, edition 2024–2025, report p. 11 |
| Lanester | 1 star, edition 2017, report p. 13 | Removal listed in edition 2024–2025, report p. 18 |
| PNR Préalpes d’Azur | Territorial distinction, edition 2019–2020, report p. 12 | Not evaluated here |
| Alpes Azur Mercantour | 2019 designation, 2,300 km² and 75 communes | 3,700 km² and 92 communes, expansion announced 2026-06-17 |

DarkSky source: [extension announcement](https://darksky.org/news/alpes-azur-mercantour-becomes-first-international-dark-sky-reserve-to-expand-its-certified-boundaries/). Programme start years: [DarkSky history](https://darksky.org/what-we-do/international-dark-sky-places/conservation/) and ANPCEN 2021 report, p. 1. No continuity of recognition between observed editions, exact individual award/expiry dates, revocation reasons, geometry or membership links are inferred. Extent states are source-derived descriptions, not reconstructed polygons.

## Reuse-first comparison

The candidate OAKE graph uses the existing RecognitionAward and RecognitionProgramme proposal; the external-only graph uses Schema.org Certification for municipal labels (a candidate modelling interpretation) and the IDSR certification, with separate PROV records. ANPCEN's 2021 report p. 5 explicitly distinguishes territorial recognition from labelling; the external-only pilot therefore uses a generic PROV entity and Dublin Core classification for the territorial case. dcterms:publisher identifies the body publishing that record, not a general equivalence with awardingOrganisation. Both graphs preserve editions, provenance, reported removals and area change without new OAKE terms. The alternative graphs are independent and should not be unioned as a single factual dataset.

| Candidate term | Result |
|---|---|
| RecognitionProgramme | Retain provisionally; the scheme is distinct from individual recognitions. |
| RecognitionAward | Retain as candidate record class for heterogeneous recognitions; consider RecognitionAwardRecord before release. Not all recognitions are certifications. |
| recognitionRecipient | schema:about works on certifications; consider reuse or a narrowly defined record relation for non-certification cases. |
| awardingOrganisation | schema:issuedBy works on certifications; do not identify publication and attribution with awarding. |
| recognitionType | dcterms:type works for classification of individual recognitions; programme offerings are a distinct relation. |
| recognitionLevel | schema:certificationRating with schema:Rating works for the 1–5 star scale; controlled SKOS levels may still be useful for non-numeric schemes. |
| validDuring | Preserve explicit validity when evidenced; do not infer from edition dates. |
| awardActivity | No evidence of individual decision dates/activities here; source publication and record-generation activity are not the awarding event. |

Schema.org references: https://schema.org/Certification, https://schema.org/certificationRating, https://schema.org/certificationStatus. The current-status property does not by itself encode historical transitions. The pilot stores a source-backed removal report rather than assigning a present-day status to an undated certification.

## Verification and release scope

Run `python -m unittest discover -s tests -p test_darksky_history_pilots.py -v` from the extracted archive or repository root. Both TTL files parsed and round-tripped with RDFLib 7.5.0 (193 and 206 triples); eight unit tests passed, including SPARQL comparisons. Pyparsing deprecation warnings occurred; no test failures. Test evidence is limited to the selected cases; no SHACL or OWL reasoner, full map export, Zenodo data, licence for ANPCEN bulk reuse, definitive URI identity, complete source coverage or GitHub CI verification was performed.

Recommend a small non-normative third Dark Sky Places ABox pilot alongside the Allsky and TESS-W pilots. Bulk loading and independent publication of the historical graph should follow source access, rights and identity checks. Keep this graph and any local SKOS concept scheme separate from the core TBox. All example IRIs are illustrative, not production identifiers. No changes to GitHub or the candidate TBox.
