# Remote collection preparation

The remote preparation module exercises the existing offline pipeline through an injected transport. No HTTP adapter, scheduled job, publication mechanism or activation flag is supplied. The default transport always refuses access. All tests use synthetic responses. Provider approval and confirmed access conditions are prerequisites for implementing the real adapter.

Four fixed endpoints are processed sequentially. The adapter contract requires a 30-second timeout, a 10 MB response limit and bytes for a successful JSON response. Retryable errors are explicitly classified by the adapter; up to three attempts with 1 and 2 second delays are supported. Invalid payloads are not retried. Actual HTTP status classification, Retry-After, redirect restrictions and streaming limits remain future adapter requirements.

Raw responses are staged in a private temporary directory and removed on exit. The existing pipeline validates and archives the graph; collection failures do not replace the last valid snapshot. Use a dedicated private output directory and a single collector process; concurrent collection status writes are not supported. No raw payload or exception text is included in collection status.

`collection-status.json` records attempt time, endpoint response receipt and attempt counts, completion time, simulation mode and success/failure. Receipt is not proof of sensor health. `freshness(output, now)` returns seconds since the oldest retrieval in the last validated snapshot, or None before any successful snapshot. Negative ages indicate a clock discrepancy. Simulation outputs must never be presented as real network indicators. Publication remains prohibited. No changes to ontology or existing identity policy.
