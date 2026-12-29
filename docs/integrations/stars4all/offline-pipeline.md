# Offline snapshot pipeline

Run from the repository root with development dependencies installed:

```sh
python -m scripts.stars4all_pipeline --input PRIVATE_INPUT --output PRIVATE_OUTPUT
```

Supply the four existing connector JSON files and `retrieval-times.json`, with keys `inventory`, `1h`, `24h`, `7d` and actual offset-aware ISO 8601 retrieval timestamps. Do not substitute processing time for retrieval time. Missing or invalid inputs fail closed. Keep both directories outside the repository and restrict access; the graph is not certified free of personal information.

Each validated snapshot contains Turtle, aggregate metrics and a manifest of input hashes and retrieval times. The identifier includes the graph content and manifest; replay is idempotent for the current blank-node-free connector. `latest.json` points to the last successfully validated snapshot. Failed runs preserve that pointer and write a separate failure status. A single-writer lock prevents concurrent updates; after a crash inspect the directory before manually removing a stale lock. No raw inputs are copied. History retention is manual. A crash between pointer and status writes can leave status stale; the pointer is authoritative for the last valid graph.

The manual GitHub workflow runs synthetic tests only, with mandatory PySHACL availability. It does not collect, upload artifacts, publish or commit data. Remote acquisition, retry policy, licensing approval, public URI migration and publication remain future work. Metrics are private dashboard inputs, not an approved public feed. Retrieval timestamps are supplied by the operator, not independently verified. No observation or operational-health claims are inferred from emission windows.
