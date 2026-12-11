# Cross-domain semantic reuse: OBSF, OBSI, SOSA/SSN, IVOA and WMO

Status: candidate integration assessment, 2026-12-11. Non-normative; no new OAKE TBox terms are proposed by this assessment.

## 1. Scope and principle

OAKE connects astronomical and atmospheric knowledge resources wherever they describe the same observing ecosystem. It distinguishes catalogue identifiers, physical entities, types, observation activities, observed properties, results and scientific topics. The same integration pattern applies to professional, amateur and participatory astronomy.

## 2. Catalogue assessment

Inputs: OBSF `facilities_1.0(1).ttl`, v1.0; OBSI `merged_IVOA-2026-05-29_instruments.ttl`, v1.0.0, supplied by the author. RDFLib 7.5.0.

| Check | OBSF | OBSI |
|---|---:|---:|
| RDF triples | 72,144 | 5,352 |
| Subjects with SKOS preferred label | 3,156 | 90 |
| Explicit subclass triples | 0 | 17 |
| Literal objects of owl:sameAs | 2,370 | 97 |
| Original Turtle parses | No | Yes |

OBSF was parsed after prepending the missing RDFS prefix in memory. The supplied source files were not modified. The catalogue class and entity identifiers use HTTPS namespaces; preserve these exact IRIs. The catalogue metadata and identity assertions require further review before any complete import. In particular, literal-valued identity assertions must not be copied as OWL identity axioms. The supplied catalogue distributions contain no explicit `dcterms:license` statements. The canonical IVOA OBSF vocabulary, however, falls under the IVOA registry default CC0 licence (unless otherwise specified), consistent with the user-provided WebVOWL screenshot. This does not establish licensing for additional content in the portal distribution or for OBSI. Verify each distribution before redistribution. The canonical OBSF vocabulary dated 2026-06-09 is explicitly preliminary; its terms may disappear without notice. Treat OBSF links as experimental and record their version and evidence. The WebVOWL screenshot reports 3,152 `skos:Concept` individuals, unlike the supplied portal Turtle which has no explicit `skos:Concept` typing. A direct RDF comparison remains pending. Preserve exact IRIs and distinguish catalogue concepts from physical entities. Neither SKOS broader/narrower relations nor matching labels alone establish physical containment or identity. See `ontoportal-astro-reuse-assessment.md` for the maturity and identifier stability policy.

### Integration decisions

| Need | Preferred source | Decision |
|---|---|---|
| Named observing facility | OBSF | Selectively reference verified catalogue entries |
| Named astronomical instrument | OBSI | Selectively reference verified catalogue entries |
| Instrument acting as observing system or sensor | SOSA | Type the individual according to its actual role |
| Physical hosting platform | SOSA | Use `sosa:Platform` and `sosa:hosts` where appropriate |
| Deployment | SOSA/SSN 2023 edition | Use `sosa:Deployment`, `sosa:deployedSystem`, `sosa:deployedOnPlatform` when applicable |
| Device type and capabilities | SAREF and relevant extensions | Evaluate separately from individual equipment identity |
| Astronomical topic | UAT / IVOA | Reuse specific concept IRIs after checking scope |
| Astronomical measured quantity | IVOA UCD | Preserve standard notation; use RDF term IRIs only after namespace and status checks |
| Atmospheric observed quantity | WMO WMDR | Reference verified codes; distinguish from results and feature of interest |
| Detected sky phenomenon | WMO Cloud Atlas, WMO code tables, IVOA / UAT | Use applicable terminology and documented classification |
| Cross-source identities | PROV-O, RDFS, OWL | Record evidence; use `rdfs:seeAlso` for tentative cross-references; assert `owl:sameAs` only after review |

Do not equate all OBSF facilities with platforms, all OBSI instruments with sensors, or missions and surveys with physical objects. No global class equivalence or import is recommended at this stage. The Green Bank example refers to a local pilot system with links to two catalogue records whose labels and source identifier Q1544579 match; this is candidate reconciliation, not a proven identity assertion.

## 3. WMO atmospheric and sky phenomena

The WMO International Cloud Atlas distinguishes hydrometeors, lithometeors, photometeors and electrometeors. Reuse this classification for meteorological phenomena, not as an exhaustive partition of every observable sky phenomenon. Polar aurora is an electrometeor in this atlas; WMO also provides an aurora code under outer-space observed variables. Upper-atmospheric clouds are covered by a separate atlas section. TLEs (sprites, jets and ELVES) are described under lightning. Stellar scintillation is also described in the atlas.

The classification, occurrence, measured property, and result code are distinct semantic layers. A halo event is not the same resource as a code describing halos. A meteor caused by meteoroid entry must not be confused with the broader meteorological use of the word meteor. Astronomical, atmospheric and anthropogenic categories can overlap; do not declare disjoint top-level OWL classes. A contrail, for example, has an atmospheric manifestation and an anthropogenic origin. Zodiacal light is an astronomical/interplanetary phenomenon even though WMO provides a code for reporting it.

### Candidate reference table

| Meaning | Official reference | Intended use |
|---|---|---|
| Cloud cover | `http://codes.wmo.int/wmdr/ObservedVariableAtmosphere/180` | Observed-property annotation |
| Air temperature | `http://codes.wmo.int/wmdr/ObservedVariableAtmosphere/12166` | Observed-property annotation |
| Solar or lunar halo | `http://codes.wmo.int/bufr4/codeflag/0-20-063/82` | Categorical detection or reporting code; does not distinguish Sun from Moon |
| Parhelia or anthelia | `http://codes.wmo.int/bufr4/codeflag/0-20-063/83` | Broader reporting code; not exact identity with parhelion alone |
| Sun pillar | `http://codes.wmo.int/bufr4/codeflag/0-20-063/84` | Categorical detection or reporting code |
| Zodiacal light | `http://codes.wmo.int/bufr4/codeflag/0-20-063/89` | Categorical reporting code |
| Aurora occurrence | `http://codes.wmo.int/wmdr/ObservedVariableOuterSpace/114` | Candidate observed-property classification, not an individual aurora event |
| Surface brightness in magnitude units | UCD `phot.mag.sb` | Candidate TESS-W quantity annotation; retain passband and unit separately |

The WMDR terms and BUFR codes are not interchangeable. The former describe observed variables, while these BUFR code-table entries describe reportable conditions. Do not claim that every Cloud Atlas category already has an official RDF concept identifier. For uncovered concepts, first check other vocabularies; if a gap persists, create a small, separately maintained SKOS scheme with source references, language tags and documented mappings. Do not mint identifiers under WMO's namespace. Check the licence of the source before copying definitions. The IVOA UCD list 1.6 contains `phot.mag.sb`; the consulted RDF representation dated 2025-04-01 explicitly remains preliminary.

## 4. Pilot graph separation

- `examples/obsf-obsi-sosa-pilot.ttl`: candidate overlay on existing Allsky and TESS-W examples and a professional catalogue cross-reference. The TESS-W ambient-air property is linked to the WMO air-temperature code; sky temperature is not. The UCD annotation is a candidate notation-based bridge, not an official RDF term assertion.
- `examples/wmo-phenomenon-pilot.ttl`: entirely synthetic halo detection to illustrate the distinction between observation, feature, property and classified result. Do not treat it as a real observation or include it in production knowledge graphs.
- Keep both outside the ontology TBox. No catalogue content import or normative OWL alignment is implied.

## 5. Verification and open work

Run `python -m unittest discover -s tests -v` from the repository root with the dependencies in `requirements-dev.txt`. The seven SPARQL smoke checks and the check against identity assertions are included in `tests/test_alignment_pilots.py` and are discovered by the existing quality-checks workflow. The tests read the repository-local examples, require no external archive or network access, and demonstrate query patterns, not OWL 2 DL consistency, full competency-question coverage or observational accuracy. The initial reference snapshot was `oake-main_202612111045.zip`.

Before release: confirm the final SOSA/SSN version and term status; review the UCD integration pattern, licence and catalogue identity evidence; check the WMO taxonomy for additional stable identifiers; reconcile the documentation with the final TBox; check whether existing vocabularies already cover any remaining phenomena. No new ontology class or property is warranted by these examples alone. Keep FRIPON integration on the existing later-release roadmap.

## References (consulted 2026-12-11)

- IVOA registry and default CC0 licence: https://www.ivoa.net/rdf/
- Official OBSF description and draft status: https://www.ivoa.net/rdf/obsfacility/2026-06-09/obsfacility.html
- W3C SOSA/SSN 2023 edition: https://www.w3.org/TR/vocab-ssn-2023/
- WMO Cloud Atlas classification: https://cloudatlas.wmo.int/en/general-classification-of-meteors.html
- Photometeors: https://cloudatlas.wmo.int/en/photometeors.html
- Electrometeors: https://cloudatlas.wmo.int/en/general-classification-of-meteors-electrometeors.html
- Scintillation: https://cloudatlas.wmo.int/scintillation.html
- TLEs: https://cloudatlas.wmo.int/en/lightning-transient-luminous-events.html
- Upper-atmospheric clouds: https://cloudatlas.wmo.int/en/upper-atmospheric-clouds.html
- WMO WMDR observed variables: https://codes.wmo.int/wmdr/ObservedVariableAtmosphere
- WMO BUFR 0-20-063: https://ci.codes.wmo.int/bufr4/codeflag/0-20-063
- WMO Aurora: https://ci.codes.wmo.int/wmdr/ObservedVariableOuterSpace/114
- IVOA UCD list 1.6: https://www.ivoa.net/Documents/UCD1%2B/20241218/EN-UCDlist-1.6-20241218.html
- IVOA preliminary RDF UCD vocabulary: https://www.ivoa.net/rdf/ucd/2025-04-01/ucd.html
