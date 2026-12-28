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

The first two responses showed UTF-8 JSON, wildcard CORS and ETag headers. Authentication requirements, conditional requests, rate limits, pagination, service guarantees and the exact semantics of `subtract` remain unverified. The observed response date for the first two requests was 2026-12-28 at approximately 21:13 UTC, according to HTTP headers; exact acquisition times for saved snapshots are not established.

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

## 6. Open questions and release blockers

- Confirm API documentation, supported windows, rate limits, authentication, coverage and identifier lifecycle with STARS4ALL maintainers.
- Confirm which records represent TESS-W versus other models or tests; investigate duplicate `stars1594` and unmatched emission identifiers.
- Confirm metadata semantics, units, authoritative fields and handling of historical or conflicting records.
- Obtain explicit reuse and redistribution conditions, attribution requirements and privacy guidance, including location precision and withdrawal mechanisms. Public accessibility and CORS do not grant redistribution rights.
- Establish a publication allowlist and test fixtures containing synthetic or appropriately authorised data.

No ontology changes or public data redistribution are proposed at this assessment stage. The next step is provider clarification and a local, non-publishing connector prototype using approved or synthetic fixtures.
