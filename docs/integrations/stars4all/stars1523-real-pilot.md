# stars1523 — real-world pilot (private review)

This standalone RDF pilot describes operator-supplied evidence, not synthetic data. It does not modify the ontology or connector. URNs are provisional and must be reconciled with the connector's confirmed sensor and inventory record identifiers before federation. Do not publish without operator approval. Private source documents and network credentials are excluded.

## Evidence and modelling

- Contemporary email (2025-11-26): emissions reported from 2025-11-25 21:00 local time (UTC+01:00); temporary obstructed setup. Installation start itself is unknown.
- Presentation slide 11 and operator confirmation: mast installation on 2026-02-26. Exact transition time unknown; date-level boundaries do not imply continuous acquisition. Current orientation vertical and view unobstructed. No independent quality certification.
- Local settings (2026-12-28): TESS-W, firmware 4.32, compilation date 2024-10-17, single channel, MQTT period 60 seconds, offset 0 Hz, C1 20.29. Configuration history before capture unknown. Single channel does not identify spectral response.
- Operator estimate: second or third hardware generation, unresolved. No formal generation classification.
- Previously reported API zero_point 20.24: not rechecked here; do not infer equivalence with C1 or a confirmed conflict. Local period does not establish API semantics for all devices.

SOSA deployment identity, OWL-Time boundaries and PROV-O source entities are used. Descriptive claims remain text where formal mappings are not yet established. No raw measurements are included because exact observation timestamps are unavailable. No SAREF4ENVI kind is asserted pending verification. No source email, screenshots, exact location or network details are distributed.

## Validation and next steps

Check one sensor, two deployments, shared date-level transition, distinct source claims, and unresolved generation. Validate against the integrated project shapes before publication; the date-level boundary may require adapting timestamp-only validation. Confirm C1 semantics, reconcile identifiers with the connector, and obtain publication approval.
