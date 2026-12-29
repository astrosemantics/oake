# Prototype identity and snapshot policy

Keep existing URNs during the prototype; no claim of public HTTP dereferenceability or permanent URI governance is made. Do not use the ontology vocabulary namespace as an instance registry without an explicit governance decision.

| Entity | Identity scope |
| --- | --- |
| Source identifier | Exact provider label, hashed without normalization; not physical identity |
| Physical sensor | Independently reviewed pilot identifier; not inferred from source label |
| Deployment | Independently documented pilot deployment; separate from sensor |
| Snapshot | Endpoint category, raw payload SHA-256 and supplied retrieval time |
| Inventory record | Snapshot and row index |
| Field claim | Record and source field |
| Emission evidence | Snapshot and exact provider label |
| Comparison assessment | Inventory snapshot, source identifier and comparison category |
| Quality metric | Stable comparison category and status |
| Quality measurement | Inventory snapshot, category and status |
| Sensor confirmation | Record, sensor and explicit evidence |

A replay with identical bytes and retrieval time is deterministic. Without a retrieval time, identical payloads cannot distinguish separate retrieval events. Changed ordering or bytes can change snapshot and record identities. A source label can be reassigned by the provider; stability of the label IRI is not proof of continuity of the physical instrument.

Previously, assessment and measurement IRIs were reused across snapshots, risking contradictory status or count values when graphs were combined. New IDs are snapshot-scoped; regenerate old prototype outputs rather than asserting equivalence. Assessments explicitly identify their inventory snapshot, including missing-value assessments. Qualification accepts only one inventory snapshot per build. Historical unions are not yet supported by the pilot queries or link function; link each snapshot independently after checking the evidence remains applicable.

The quality workflow installs pinned PySHACL and now explicitly checks its import before running tests. Actual GitHub execution must be verified in the PR logs. No network collection or publication is enabled by this change. A future HTTPS instance namespace requires ownership, resolution, versioning and privacy decisions.
