# STARS4ALL API assessment

**Status:** Preliminary empirical assessment — 28 December 2026  
**Target:** OAKE v0.2.0 — [issue #206](https://github.com/astrosemantics/oake/issues/206)

## 1. Sources and method

The public-facing [Grafana map](https://tess.dashboards.stars4all.eu/d/tess_network_map/map?orgId=1) was inspected using Chrome network developer tools. Four JSON snapshots supplied by the investigator were parsed locally. Counts below use exact, case-sensitive identifiers, without trimming or automatic reconciliation. Snapshots are not necessarily simultaneous. No live API request was performed during this analysis.

| Endpoint | Observed response |
|---|---|
| `https://api.stars4all.eu/photometers` | GET, HTTP 200, JSON array of records, 460605 bytes |
| `https://api.stars4all.eu/photometers_emitting?subtract=1h` | GET, HTTP 200, JSON array of identifiers |
| `https://api.stars4all.eu/photometers_emitting?subtract=24h` | JSON array supplied |
| `https://api.stars4all.eu/photometers_emitting?subtract=7d` | JSON array supplied |

The first two responses showed UTF-8 JSON, wildcard CORS and ETag headers. Authentication requirements, conditional requests, rate limits, pagination, service guarantees and the production semantics of `subtract` remain unverified (historical implementation examined in section 6). The observed response date for the first two requests was 2026-12-28 at approximately 21:13 UTC, according to HTTP headers; exact acquisition times for saved snapshots are not established.

## 2. Inventory profile

659 records, 658 distinct `name` values; `stars1594` occurs twice. These are counts of source records and identifiers, not verified counts of physical TESS-W instruments. Instrument model and identifier persistence require confirmation.

| Nested field | Records containing field | Coverage |
|---|---:|---:|
| `info_location.latitude`, `longitude`, `country`, `place` (each) | 659 | 100% |
| `info_location.town` | 657 | 99.7% |
| `info_location.region` | 632 | 95.9% |
| `info_tess.period` | 659 | 100% |
| `info_tess.zero_point` | 620 | 94.1% |
| `info_tess.filters` | 523 | 79.4% |
| `info_tess.local_timezone` | 521 | 79.1% |
| `info_org.name` | 537 | 81.5% |
| `info_org.web_url` | 382 | 58.0% |
| `info_org.logo_url` | 317 | 48.1% |
| `info_org.description` | 305 | 46.3% |

Coverage denotes key presence, not validity or non-empty content. Legacy top-level fields coexist with nested metadata and may disagree. Numeric strings, empty values, differing filter labels and timezone representations require explicit transformation rules. The inventory includes contact fields and potentially sensitive location information; raw snapshots must not be committed to the public repository.

## 3. Recent emission and reconciliation

| Indicator | 1h | 24h | 7d |
|---|---:|---:|---:|
| Distinct emitting identifiers | 407 | 424 | 844 |
| Exact inventory matches | 265 | 273 | 415 |
| Emitting identifiers without exact inventory match | 142 | 151 | 429 |
| Inventory identifiers without matching emission | 393 | 385 | 243 |
| Matched inventory fraction | 40.27% | 41.49% | 63.07% |
| Duplicate emission identifiers | 0 | 0 | 0 |

The 1h set is a subset of the 24h set, which is a subset of the 7d set. This supports, but does not prove, the proposed interpretation of the time-window parameter. `stars1523` occurs in the inventory and all three emission lists. Case variants, nonstandard identifiers and apparent test labels require investigation. Do not merge them automatically or interpret unmatched identifiers as new physical instruments. Absence of recent emission is not evidence of failure, retirement or inactivity outside the observed window.

## 4. Semantic requirements

- Distinguish source identifier, catalogue record, physical instrument, observing system, configuration, deployment and network participation.
- Preserve original identifiers and field-level provenance; represent conflicting values without silently selecting a winner.
- Qualify emission evidence by source, requested window, retrieval time and matching method. Separate observed emission from operational status.
- Evaluate existing terms from PROV-O, SOSA/SSN, OWL-Time, GeoSPARQL, Dublin Core, ORG and QUDT before introducing OAKE terms. Confirm units, field meanings and coordinate reference system before mapping.
- Keep unmatched emission identifiers as unresolved source evidence, not automatically typed TESS-W instruments.
- Use stable graph identifiers independent of ontology releases; document compatible ontology versions and mapping versions.

## 5. Proposed connector architecture

1. Fetch inventory and emission snapshots independently, with bounded retries, timeouts and conditional requests if supported.
2. Validate response structure and detect unexpected changes; compute exact-match reconciliation and quality metrics.
3. Apply an explicit allowlist of publishable fields and documented mapping rules; retain provenance without publishing raw contact data.
4. Generate RDF, validate with SHACL and reproducible SPARQL tests, including duplicate identifiers, unmatched emissions and missing fields.
5. Publish validated distributions and machine-readable monitoring metadata atomically; preserve last valid outputs on failure.
6. Expose inventory counts, match counts, time windows, freshness, source availability, validation and synchronisation status separately in the ecosystem portal (#207).

Provisional schedule: inventory and 7d activity daily; 1h and 24h activity hourly. Confirm acceptable request frequency with the provider before enabling scheduled collection. Historical emission snapshots are not a substitute for scientific measurement archives.

## 6. Historical source-code assessment (2026-12-28)

Three supplied repository archives were inspected statically; no external code was executed and no live requests were made. These historical revisions are evidence of implementation intent, not proof of the current production deployment.

| Repository | Inspected revision | Relevant files |
|---|---|---|
| [photometer-api](https://github.com/STARS4ALL/photometer-api) | `30c935f5de6f2cc6587e164d63e2f0ede114126a` | `server.js`, `models/tess.js`, `models/observation.js` |
| [photometer-portal](https://github.com/STARS4ALL/photometer-portal) | `4bb47cd787d5b2a209cb3bb2764e98ce0521f6c1` | `src/_services/tess.service.js` |
| [b2share](https://github.com/STARS4ALL/b2share) | `6e727a4575acaa6351fb7056fff424c5e72d89e6` | `load_photometers.py`, `publish_api_datasets.py`, `README.md` |

### 6.1 Emission semantics and identity

The historical API [emission handler](https://github.com/STARS4ALL/photometer-api/blob/30c935f5de6f2cc6587e164d63e2f0ede114126a/server.js#L443-L463) defaults to 24 hours and uses Moment subtraction for supplied windows, including 1h, 24h and 7d. It selects distinct `name` values with `tstamp` strictly greater than the computed threshold. The observation model binds `Last` to `last_observations`, whereas the photometer model binds inventory records to `tess`. This explains how the sets can differ, but does not establish the cause of individual mismatches. The historical handler does not explicitly impose an upper timestamp bound. Production equivalence remains unverified.

The B2SHARE script assigns `photometer.name` to `instrument_id` (lines 77–89), supporting its use as a source identifier. The portal service also uses name and MAC for record access and updates. Neither source establishes global uniqueness, permanence or physical instrument identity. Keep exact matching and duplicate detection; do not expose MAC addresses or use them for public graph identifiers.

### 6.2 Metadata model

`models/tess.js` defines separate organisation, location, contact, image and instrument parameter structures. Legacy flat fields are commented out in this revision. This supports investigating nested fields as the newer representation, but does not establish precedence for conflicting live values. The model declares numeric coordinates, zero point and period, but does not specify their units or coordinate reference system. The portal supports metadata updates; historical validity intervals cannot be inferred from the current record alone.

The B2SHARE community-specific template includes `device_type`, `instrument_id`, `firmware_version`, `field_of_view`, `number_of_channels`, `filters_per_channel`, `measurement_direction_per_channel`, `zero_point`, `position`, `standard` and `supplier`. These are candidate mapping requirements, not verified values for all devices. Several values are fixed template defaults; the script updates only selected fields per photometer. Missing fields may leave previous template values in place. Do not treat template defaults as instrument facts.

### 6.3 Licensing evidence and limits

The historical [B2SHARE metadata template](https://github.com/STARS4ALL/b2share/blob/6e727a4575acaa6351fb7056fff424c5e72d89e6/load_photometers.py#L8-L64) declares CC BY-SA 4.0, open access, and STARS4ALL as creator and publisher for measurement datasets. Its test title and the README reference to a test B2SHARE community limit the evidential scope. The submission script requests a submitted publication state; successful public deposit and the licence of any specific published record have not been verified.

This is positive historical evidence for a measurement-data licensing policy, not confirmation of current API metadata redistribution rights. The repository's Apache-2.0 software licence is separate. Verify current published dataset records and obtain provider clarification on metadata, database rights, attribution, share-alike obligations and personal information. If CC BY-SA applies to the derived graph, document its licence separately from the OAKE ontology and connector code. Do not publish raw records, contact details, MAC addresses or unapproved precise locations.

### 6.4 Implementation decisions pending confirmation

Proceed with a local, read-only prototype using saved or synthetic fixtures. Use only the inventory and emission endpoints already identified; do not use portal update or credential-dependent routes. Keep raw inputs and generated real-data graphs outside the public repository. Treat production scheduling and public graph publication as separate approval gates. Preserve the existing provisional synchronisation schedule as a proposal only.

## 7. Open questions and release blockers

- Confirm API documentation, supported windows, rate limits, authentication, coverage and identifier lifecycle with STARS4ALL maintainers.
- Confirm which records represent TESS-W versus other models or tests; investigate duplicate `stars1594` and unmatched emission identifiers.
- Confirm metadata semantics, units, authoritative fields and handling of historical or conflicting records.
- Obtain explicit reuse and redistribution conditions, attribution requirements and privacy guidance, including location precision and withdrawal mechanisms. Public accessibility and CORS do not grant redistribution rights.
- Establish a publication allowlist and test fixtures containing synthetic or appropriately authorised data.

No ontology changes or public data redistribution are proposed at this assessment stage. The next step is provider clarification and a local, non-publishing connector prototype using approved or synthetic fixtures.
