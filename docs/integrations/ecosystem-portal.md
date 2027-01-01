# Ecosystem dashboard navigation

The existing landing page remains the primary entry point. Its original CSS is extracted into a shared asset; five direct links lead to compact dashboard pages. There is no intermediate portal page. WIDOCO language pages and RDF distributions remain unchanged.

## External registries dashboard

The dashboard provides:

- Instant search, sortable columns and status and category filters.
- Dynamic catalogue counters.
- Historical registration, publication, submission and detection dates.
- Last verification dates.
- Version indicators comparing documented stable indexed versions with the published ontology release. Unknown or non-stable versions and pending requests have no indicator.
- Catalogue visual identities and external record links.
- Machine-readable JSON metadata.

Registered records, automatic indexations and pending registration requests are explicitly distinguished. Unknown dates are not inferred.

The dashboard was established on 2026-12-29.

## Monitoring coverage

| Catalogue | Monitoring method |
|---|---|
| LOV | API |
| OntoPortal-Astro | Authenticated API |
| FAIRsharing | Public JSON-LD |
| Bioregistry | API |
| BARTOC | GitHub registration request |
| SchemaScope | GitHub issue and pull request |
| prefix.cc | Namespace lookup |
| NFDI4DS / AIX-LEU | Search results and Zenodo metadata matching |

BARTOC and SchemaScope monitoring is partial: request closure or pull request merging does not independently establish catalogue registration.

## Data architecture

- `config/catalogue-discovery.json`: declared catalogue metadata and historical evidence.
- `config/external_registries.json`: monitoring configuration.
- `scripts/check_external_registries.py`: external evidence collection.
- `scripts/consolidate_registries.py`: evidence consolidation.
- `scripts/archive_registry_evidence.py`: public evidence retention and replay.
- `automation/external-registries-history`: dedicated Git branch for retained monitoring evidence.

## Automated monitoring and publication

The external registry monitoring workflow generates a structured JSON report validated against the monitoring report schema.

Selected public evidence is retained in the dedicated history branch. Reprocessing an identical report does not create duplicate history entries.

During the WIDOCO build, retained evidence is replayed over declared catalogue metadata. Temporary service failures do not erase previously confirmed information.

The static dashboard build does not query external catalogues directly. If retained evidence is unavailable or cannot be processed, declared catalogue metadata remains the fallback.

Dashboard verification dates represent dated evidence, not live service availability.

## Other ecosystem dashboards

FAIRness and quality dashboards link existing project evidence. Development graph references are explicitly distinguished from the published ontology release.

The landing page JSON-LD links dashboard pages and JSON downloads without asserting catalogue equivalence.

## Future work

- Extend automated catalogue registration verification.
- Integrate validated pipeline metrics.
- Extend multilingual and sitemap coverage.
- Improve monitoring provenance and historical visualisation.
