# When did the Kergreach deployments begin?

Load the [TESS-W example](../examples/tess-stars1523.ttl), the
[Allsky example](../examples/allsky-kersaint-plabennec.ttl) and the
[OWL-Time companion](../examples/kergreach-deployment-periods.ttl) into
one default graph. Run the [deployment starts query](../queries/kergreach-deployment-starts.rq).

| System | Deployment | Recorded start date |
| --- | --- | --- |
| TESS-W stars1523 | stars1523-deployment-2025 | 2026-02-26 |
| Allsky | allsky-deployment-2026 | Not returned (late September 2026, approximate) |

The companion extends the existing deployment IRIs. Each deployment has
its own interval and beginning. The interval belongs to the deployment
at Kergreach. It does not describe the lifetime of the instrument or the
validity of a particular equipment configuration.

Only the TESS-W permanent deployment supplies an exact date through `sosa:startTime`.
The companion repeats the known date using [OWL-Time](https://www.w3.org/TR/owl-time/)
via `time:hasTime / time:hasBeginning / time:inXSDDate`.
Keep both values in sync when correcting a date. The [tests](../tests/test_kergreach_periods.py)
check the two representations against each other.

Following the [temporal conventions](temporal-conventions.md), the dates
carry day precision. Neither a time of day nor a time zone is inferred.
Neither deployment has a recorded end. The records therefore establish
neither continuous operation nor simultaneous activity. A query requiring
two timestamp bounds will omit both records.

This optional example graph is separate from the published ontology.
