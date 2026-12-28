# STARS4ALL offline prototype (#206)

Experimental source-evidence graph, not an authoritative instrument registry. Run from repository root with the existing development requirements installed. Keep inputs and outputs outside the repository in a private directory.

```sh
python scripts/stars4all_connector.py --input /path/to/private/snapshots --output /path/to/new/private/output
python -m unittest discover -s tests -p test_stars4all_connector.py -v
```

Inputs: `stars4all-photometers.json`, `stars4all-emitting-1h.json`, `stars4all-emitting-24h.json`, `stars4all-emitting-7d.json`. Offline acquisition times remain unknown. Optional `--live` replaces `--input` for one manual collection (four requests, timeout, size limit, no retries); confirm access conditions before use. No scheduler or publication workflow is installed. Output requires SHACL conformance and a new directory. No raw payloads are exported. Identifiers themselves may still be sensitive: do not publish output until approved.

Exact case-sensitive matching preserves source strings, counts duplicates, and retains unmatched evidence. The RDF uses PROV-O and Dublin Core plus provisional local URNs, not new OAKE ontology terms. Snapshot hashes identify payloads; live timestamps represent retrieval completion, not measurement time. Duplicate rows collapse to identifier evidence; no conflicting descriptive values are mapped yet. No coordinates, contacts, organization names, calibration or instrument types are exported. Absence of emission does not imply failure. Metrics are preliminary inputs for #207, not a production dashboard contract.

Next: confirm licensing, identifier semantics and field mappings, add descriptive metadata with field-level provenance, strengthen SHACL, test live access and design atomic scheduled publication. No ontology changes in this prototype.
