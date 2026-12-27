# External property audit (#195, #196)

Status: evidence collection pending. The inventory records 73 predicates reported as undeclared annotation properties by ROBOT 1.9.8, plus the DataCite ResourceIdentifier class in the audit script. These diagnostics do not establish the upstream OWL types.

Run `python scripts/audit_external_properties.py --output external-property-evidence.json` from the repository root. The report records retrieval URLs, hashes, explicit types, domains, ranges, deprecation statements and local usage counts. Publisher endpoints are candidates and must be checked for authority and version. Missing declarations or retrieval errors are not evidence of absence. Blank-node identifiers in domains/ranges are not stable across parses. The script does not follow OWL imports or infer types. Review the report before committing it.

## Decision rule

Preserve original RDF semantics. Do not declare object or datatype properties as annotation properties merely to satisfy the OWL profile checker. Maintain the generated logical projection and SHACL validation of the complete RDF graph while reviewing possible architectural alternatives. Full-distribution OWL 2 DL conformity is not currently established.
