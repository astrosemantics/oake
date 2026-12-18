# Review overlapping deployments

Which distinct deployments of the same system share time, and for how long?
Run the [SPARQL query](../queries/deployment-overlaps.rq) on a single default
graph. Each row gives the shared system, two deployment IRIs and the start
and end of their intersection. The order of the IRIs avoids mirrored pairs.
It does not indicate which deployment started first.

## Reproduce the boundary case

The [fictional Allsky history](../examples/allsky-deployments.ttl) gives
no rows. Deployment A ends exactly when B begins. Under the
[temporal conventions](temporal-conventions.md), the end is exclusive.

In a copy of that graph, move only B's start to 2025-12-31T23:00:00Z.
The result for the camera is one interval from 2025-12-31T23:00:00Z
up to 2026-01-01T00:00:00Z. The [tests](../tests/test_deployment_overlaps.py)
make this change in memory. Run them from the repository root with:

```sh
python -m unittest discover -s tests -p test_deployment_overlaps.py
```

## Scope and interpretation

- Compare named SOSA deployments sharing the same deployed system RDF term.
  Different systems may operate at the same site without being paired.
- Follow each explicitly typed OWL-Time interval independently. Use
  `time:inXSDDateTimeStamp` on both endpoints. Only when no typed interval
  exists, use the direct SOSA start and end together.
- Supply a single valid timestamp per endpoint with an explicit UTC offset
  or Z. Check ambiguous or malformed values separately before running the
  query. Multiple intervals may yield several distinct intersections.
- Both intervals must have positive duration. The later start must precede
  the earlier end. Equal and nested periods qualify.
- Review the deployment context before treating a match as a conflict.
  Concurrent records may be intentional. The query creates no assertions.

An empty result does not establish that all histories are conflict-free.
For example, the [Kergreach records](kergreach-deployment-periods.md)
have only day-level starts and no recorded ends. Use the
[coverage query](../queries/deployment-period-coverage.rq) to identify
gaps before interpreting results.
