# Which deployment dates are available?

Use the [coverage query](../queries/deployment-period-coverage.rq) to find
missing dates before asking which deployments were active at an instant.
It returns the deployment, interval (if present), start, end and a computed
coverage label. The labels exist only in the query results.

| Coverage | Available values | Interpretation |
| --- | --- | --- |
| `both` | Start and end | Check precision, time zones and ordering before comparing instants. |
| `start-only` | Start | The end is unknown. Continued operation is unconfirmed. |
| `end-only` | End | The start is unknown. No earlier start can be inferred. |
| `neither` | No supported value | Inspect the source for missing dates or other encodings. |

## Reproduce the Kergreach result

Load the [TESS-W](../examples/tess-stars1523.ttl) and
[Allsky](../examples/allsky-kersaint-plabennec.ttl) examples into a single
default graph. Run the query, add the [OWL-Time companion](../examples/kergreach-deployment-periods.ttl)
and run it again. The second run also returns the interval IRIs.

| Deployment | Start | End | Coverage on both runs |
| --- | --- | --- | --- |
| stars1523-deployment-2025 | 2026-02-26 | unbound | start-only |
| allsky-deployment-2026 | unbound | unbound | neither |

The Allsky start is described as late September 2026 (approximate); the query intentionally does not convert it to an exact date.

The [fictional deployment history](../examples/allsky-deployments.ttl)
provides two examples of `both`. The [tests](../tests/test_deployment_period_coverage.py)
construct end-only and undated records in memory.

## Selection rules

1. Start with resources typed as `sosa:Deployment`.
2. Read each `time:hasTime` resource typed as `time:Interval` separately.
   Read each endpoint through `time:inXSDDate` or `time:inXSDDateTimeStamp`.
   An instant without a supported value leaves the corresponding variable unbound.
3. Only when no such interval exists, read `sosa:startTime` and
   `sosa:endTime` directly. This avoids assigning a deployment-level date
   to the wrong interval. A partial interval can therefore yield less
   information than the direct SOSA properties.
4. Keep original values and datatypes. Multiple values for a bound can
   produce multiple rows. Investigate these before counting deployments.

This inventory checks the presence of values only. It does not validate
datatypes, check chronology, substitute today's date or infer activity.
See the [temporal conventions](temporal-conventions.md) for precise
interval comparisons.
