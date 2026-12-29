# Cross-graph pilot queries and identifier policy

Issue #206. Offline demonstration against the explicitly reviewed stars1523 link.

## Query catalogue

Run the SELECT queries under `queries/stars4all/` against the combined graph returned by `scripts.stars1523_link.link` or its validated `linked.ttl` output. No remote endpoint is required.

| Query | Result |
| --- | --- |
| pilot-history.rq | Deployment, interval and documentary source |
| pilot-emission.rq | Membership in each captured emission list, source endpoint and retrieval time if known |
| pilot-network-claims.rq | Original inventory fields, values and snapshot provenance |
| pilot-calibration.rq | Local C1 alongside available network zero-point claims, with separate sources |
| pilot-configuration.rq | Documented firmware and configuration description |

A false membership flag means only that the identifier was not listed in that snapshot, not that the instrument was offline. Missing retrieval time remains unbound. Calibration values are juxtaposed without asserting semantic equivalence, temporal comparability or contradiction. Configuration descriptions remain textual where the pilot has no structured properties. History rows are per documentary source, not a count of deployments.

## Identifier policy (provisional)

Retain existing URNs without migration in this lot. The source identifier is derived from the exact source string; the inventory record is snapshot- and row-specific. Neither identifies a physical instrument. The reviewed pilot sensor URI is independent of the source record. A confirmation links the two with evidence, not owl:sameAs. A new snapshot can produce a new record and confirmation. Existing comparison and metric URNs are scoped to a single built snapshot set; do not merge successive builds as a historical dataset without revising these identifiers. Future public persistent HTTP identifiers require a documented namespace owner, resolution policy and migration plan; no new public namespace is minted here.

## Validation and release boundary

`python -m unittest discover -s tests -p 'test_stars*.py' -v` runs the existing connector/link tests and the five new query tests plus positive/negative SHACL tests. The query fixture uses synthetic network data and the published documentary pilot. The SHACL test removes the confirmed sensor link to check rejection. PySHACL is already pinned in requirements-dev.txt and the existing quality-checks workflow discovers these tests. Local execution without PySHACL skips those checks; CI must confirm them. No live collection or network data publication is authorised by this lot.
