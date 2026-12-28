# STARS4ALL semantic alignment

Status: proposed implementation profile for OAKE v0.2.0 — issue #206.

## 1. Historical background

SAREF4ENVI was developed with STARS4ALL domain experts. Its original photometer use cases provide a relevant conceptual foundation. OAKE complements this work by connecting instruments, deployments, networks, organisations, data services and qualified evidence across independently governed graphs.

## 2. Version comparison

The following statements were checked against the published ETSI ontology references, not against a locally parsed import closure.

| Term | v1.1.2 | v2.1.1 |
| --- | --- | --- |
| `s4envi:TESS` | OWL class, subclass of Photometer | Individual of `saref:DeviceKind`, `skos:broader` Photometer |
| `s4envi:Photometer` | Subclass of `saref:Sensor`, existential restriction on `saref:measuresProperty` with `s4envi:LightProperty` | Individual of `saref:DeviceKind`, with `saref:observes` links to light properties |
| SAREF Core dependency | v3.2.1 | v4.1.1 |
| Spatial modelling | WGS84-based | GeoSPARQL-based patterns |

Both releases share the same term namespace. Do not combine their axioms or use the current TESS individual as an OWL class. The historical release is a conceptual reference, not a second runtime dependency.

## 3. Mapping profile

The mappings below are proposed, not implemented. Source assertions must remain distinguishable from accepted domain facts.

| Source field or concept | Candidate representation | Decision / condition |
| --- | --- | --- |
| `name` | `dcterms:identifier` | Attach to registry record; physical instrument identity requires confirmation. Preserve exact identifier. |
| Confirmed physical sensor | `sosa:Sensor` | Generic instrumental backbone; do not infer from identifier syntax. |
| Confirmed TESS family | `saref:hasDeviceKind` / `s4envi:TESS` | Optional candidate; verify core property axioms before use. Does not distinguish TESS-W from other variants. |
| Light magnitude | `s4envi:LightMagnitude`, `sosa:observes` | Candidate for confirmed measurement capability; check compatibility of property typing. Not a mapping for zero point. |
| `zero_point`, `info_tess.zero_point` | Qualified calibration parameter; QUDT candidate | Preserve values and provenance separately; confirm calibration semantics and unit before normalization. |
| `filters`, `info_tess.filters` | Qualified configuration evidence | Preserve source strings; do not infer filter model or spectral response. |
| `info_tess.period` | `s4envi:Period`, `s4envi:TransmissionPeriod`, `s4envi:ObservationFrequency` | Deferred: confirm whether field represents acquisition or transmission and its unit. Frequency is not a period. |
| `info_location` territorial labels | Qualified place evidence | Preserve source labels; do not assert geographic identity without reconciliation. |
| Coordinates | GeoSPARQL feature and geometry | Deferred pending publication permission, precision and CRS verification. |
| Organisation metadata | W3C ORG candidate | Do not infer ownership or operator role from a name. |
| Recent emission lists | PROV-O snapshot and time-window evidence | Evidence of recent data reception, not proof of instrument health or deployment status. |
| Source conflicts and missing values | PROV-O, DQV candidates | Retain competing claims and distinguish absence from contradiction. |

The current ETSI reference declares LightMagnitude as an individual of LightProperty, and TransmissionPeriod as a SAREF Property with a broader Period concept. These are not measurement values or units.

## 4. Modelling decisions

- Use SOSA/SSN for confirmed physical sensors and observations; keep registry records, instruments, configurations and deployments distinct.
- Reuse current SAREF4ENVI terms selectively. Do not require DeviceKind modelling across OAKE graphs.
- Use GeoSPARQL for spatial interoperability and PROV-O for evidence provenance; use QUDT only where quantities and units are verified.
- No new OAKE vocabulary or OWL import is introduced by this document. Do not assert equivalence between SAREF and SOSA terms without checking semantics.
- Preserve source autonomy, conflicting metadata and incomplete information. Do not publish personal contact details or precise private locations by default.

## 5. Implementation and validation

Before changing the connector:

1. Retrieve versioned RDF serializations and dependencies; record version IRIs and checksums. Inspect term declarations, domains, ranges, restrictions and relevant entailments. The full RDF/import closure has not yet been checked.
2. Confirm API identifier semantics, calibration parameters, period meaning and units. Use offline or synthetic fixtures until automated access and redistribution conditions are clarified.
3. Add a minimal confirmed-instrument fixture and a registry-only fixture. Keep unconfirmed instrument kinds and ambiguous values unasserted.
4. Test with SPARQL and SHACL: exact identifiers, distinct record and sensor identity, provenance, conflicting values, no inferred unit, no TESS classification from a name, and no leakage of restricted location/contact information.
5. Run reasoning and regression checks against the selected ontology versions before enabling mappings. Document any unresolved compatibility issues.

No connector changes, reasoning run or SHACL execution are claimed by this document. Public graph release remains conditional on source permissions and privacy review.

## References

- ETSI SAREF4ENVI v1.1.2: https://saref.etsi.org/saref4envi/v1.1.2/ (Physical Object Hierarchy; ontology reference for Photometer and TESS).
- ETSI SAREF4ENVI v2.1.1: https://saref.etsi.org/saref4envi/v2.1.1/ (ontology reference for TESS, Photometer, LightMagnitude, Period and TransmissionPeriod).
- W3C SOSA/SSN: https://www.w3.org/TR/vocab-ssn/ (candidate reference for subsequent axiom review).
- OAKE issue #206: https://github.com/astrosemantics/oake/issues/206.
