# STARS4ALL offline prototype (#206)

Experimental source-evidence graph, not an authoritative instrument registry. Run from repository root with the existing development requirements installed. Keep inputs and outputs outside the repository in a private directory.

```sh
python scripts/stars4all_connector.py --input /path/to/private/snapshots --output /path/to/new/private/output
python -m unittest discover -s tests -p test_stars4all_connector.py -v
```

Inputs: `stars4all-photometers.json`, `stars4all-emitting-1h.json`, `stars4all-emitting-24h.json`, `stars4all-emitting-7d.json`. Offline acquisition times remain unknown. Optional `--live` replaces `--input` for one manual collection (four requests, timeout, size limit, no retries); confirm access conditions before use. No scheduler or publication workflow is installed. Output requires SHACL conformance and a new directory. No raw payloads are exported. Identifiers themselves may still be sensitive: do not publish output until approved.

Exact case-sensitive matching preserves source strings, counts duplicates, and retains unmatched evidence. The RDF uses PROV-O and Dublin Core plus provisional local URNs, not new OAKE ontology terms. Snapshot hashes identify payloads; live timestamps represent retrieval completion, not measurement time. Duplicate rows collapse to identifier evidence; no conflicting descriptive values are mapped yet. No coordinates, contacts, organization names, calibration or instrument types are exported. Absence of emission does not imply failure. Metrics are preliminary inputs for #207, not a production dashboard contract.

Next: confirm licensing, identifier semantics and field mappings, add descriptive metadata with field-level provenance, strengthen SHACL, test live access and design atomic scheduled publication. No ontology changes in this prototype.

## Descriptive evidence extension

Each inventory row is a separate PROV entity linked to its snapshot and exact source identifier. Duplicate rows and conflicting top-level/nested values remain distinct. An allowlist exports scalar claims only: `zero_point`, `filters`, `info_tess.zero_point`, `info_tess.filters`, `info_tess.period`, `country`, `info_location.country`. Blank, non-scalar and oversized values are omitted; metrics count exported claims, not validated measurements. Country labels are not normalized. No coordinates, organization names, contact details or free-text descriptions are deliberately selected. This is not a guarantee of anonymization: even allowlisted source strings and identifiers can contain unexpected personal data. Keep all outputs private.

Each claim uses RDF value and PROV derivation; provisional field paths retain source semantics. No physical sensor, calibration event, quantity unit, deployment, organization or country entity is inferred. SOSA/SSN, SAREF4ENVI, QUDT, GeoSPARQL, ORG, OWL-Time, DCAT and DQV mappings remain candidates pending confirmation of field semantics and privacy policy. The earlier statement that no calibration fields are exported is superseded: raw zero-point claims are now retained, without interpreting their units or validity. No ontology changes or publication automation.

## Qualification and quality metrics

Comparisons group claims by exact inventory identifier and source field family, including duplicate rows. Numeric values are compared as finite decimals; text uses whitespace trimming and Unicode case folding only. Raw claims remain unchanged. `missing`, `single`, `agreement`, `divergent` and `uncomparable` are mutually exclusive per identifier and family. Divergence is a candidate discrepancy, not proof of contradiction; agreement is not independent verification. Counts use distinct inventory identifiers as denominator, not emitting-only identifiers. SKOS concepts categorize source fields; DQV measurements describe the inventory snapshot. Assessment links retain all compared claims. These local concepts are provisional. Live collection is now disabled pending provider confirmation, superseding the earlier optional live mode.

| Candidate standard | Mapping decision |
|---|---|
| SOSA/SSN and SAREF4ENVI | Deferred: source identifiers are not yet confirmed physical sensors; no observation or device class inferred. |
| QUDT | Deferred: zero-point meaning and period units require confirmation; numeric comparison is not unit conversion. |
| GeoSPARQL | Deferred: country labels are not geographic entities and precise coordinates remain excluded. |
| SKOS, Dublin Core, PROV-O | Field categories, classification and evidence provenance implemented. |
| DQV | Snapshot-level counts implemented; no claim of instrument quality. |

No ontology modification, new dependency or public graph publication. All outputs remain private.


## Territorial and organisational evidence

The offline connector retains the declared `info_location.region` and
`info_location.sub_region` labels as source claims, with the same record-level
PROV-O provenance and comparison metrics as country. Labels are not resolved
territorial identities; no GeoSPARQL feature, geometry, CRS or containment
relationship is asserted. Town, place and coordinates remain excluded.

For `info_org.name`, only the presence of a non-empty string accepted by the
existing field filter is retained per inventory record. Aggregate counts use
records, not distinct identifiers or organisations. A present name does not
establish an organisation's identity, legal status or role. No ORG individual
or membership is asserted. Names, contacts and organisation URLs are excluded.
GeoSPARQL and ORG mappings remain candidates pending identity, role, privacy
and reuse clarification. Free-text territorial labels may themselves contain
unexpected information: all outputs remain private. No live access is enabled.

## Explicit instrumental confirmation

The optional Python function `add_confirmed_sensor(graph, record, sensor, evidence)`
implements a minimal SOSA sensor pattern with a separate qualified confirmation
entity and PROV-O source evidence. It is not called by `build` or the CLI.
The caller must independently verify identity, evidence and permission; structural
checks do not establish truth. The synthetic regression fixture demonstrates the
pattern without asserting any real STARS4ALL sensor identity. Record and sensor
IRIs must differ. No device kind, observation capability, calibration event,
filter response or period unit is inferred. SAREF4ENVI mappings remain deferred
until the versioned RDF axioms and provider semantics are verified. Existing
zero-point, filter and period claims retain their original provenance. SHACL
checks the confirmation structure, not the authenticity of the source.
