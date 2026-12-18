# Validate deployment dates

Use the optional [deployment time profile](../shapes/deployment-time-pilot.ttl)
to check a graph of SOSA deployments before running the
[overlap query](../queries/deployment-overlaps.rq). The profile targets
`sosa:Deployment`. It adds no ontology axioms. The chronological check
uses SHACL-SPARQL, so use a validator with SPARQL constraints enabled.

## What the profile checks

| Input | Rule |
| --- | --- |
| Direct SOSA start or end | Allow zero or one value for each property. |
| Calendar day | Use an unzoned YYYY-MM-DD literal typed as `xsd:date`. |
| Direct timestamp | Supply `xsd:dateTime` or `xsd:dateTimeStamp` with Z or a numeric UTC offset. |
| Deployment linked via `time:hasTime` | Each linked resource must be a `time:Interval`. Check each interval separately. |
| Interval beginning or end | Allow at most one instant per bound. Omit an unknown bound. |
| Supplied instant | Require `time:Instant` and exactly one supported value via `time:inXSDDate` or `time:inXSDDateTimeStamp`, with the corresponding datatype. |
| Two calendar days | Reject a decreasing date. The same day leaves the duration unknown. |
| Two timestamps | Require a positive duration after accounting for offsets. |

The profile applies to deployments only. It leaves observation result
times, configuration histories and relationship validity records unchanged.
The [temporal conventions](temporal-conventions.md) explain the precision rules.

## Interpret the result

Conformance can include incomplete periods. Inspect the
[coverage query](../queries/deployment-period-coverage.rq) for missing
bounds. A day and a timestamp have different precision, so the profile
leaves their order unresolved. It never combines SOSA and OWL-Time bounds
or checks general agreement between representations. The
[Kergreach tests](../tests/test_kergreach_periods.py) separately check
agreement for those two examples.

Overlaps between deployments remain candidates for review. They do not
trigger a violation here.

## Run locally

From the repository root with the development dependencies installed:

```sh
python -m unittest discover -s tests -p test_deployment_time_shacl.py -v
```

The [tests](../tests/test_deployment_time_shacl.py) run Meta-SHACL and
validate the two Kergreach examples with their companion graph, the
fictional Allsky history and synthetic edge cases. They use no inference
or external imports. Always include the source deployments when checking
a companion graph. A graph without targeted nodes can pass vacuously.
