# Temporal conventions in OAKE

These conventions describe how OAKE examples and queries interpret time.
They do not add OWL axioms, change the ontology version or impose new SHACL
constraints. The interval boundary rule below is an OAKE query convention.

## Choose the time that answers the question

| Question | Representation in the examples |
| --- | --- |
| When was a configuration or deployment in effect? | Follow `time:hasTime` to an interval in the Allsky interval examples. |
| When was a recorded relationship valid? | Use `oake:validDuring` on the relationship record. This subproperty of `time:hasTime` points to a `time:Interval`. |
| When did a participation activity take place? | The activity example uses `prov:startedAtTime` and `prov:endedAtTime`. |
| When did the observed phenomenon occur? | Use `sosa:phenomenonTime` when the source provides it. |
| When did the observation produce its result? | Use `sosa:resultTime`. Record later processing and publication separately. |

The [participation activity](../examples/network-participation.ttl) and the
[participation record](../examples/network-participation-record-pilot.ttl)
illustrate different representations. Do not copy activity timestamps into
a validity interval without evidence that the periods coincide.

Similarly, the [recognition example](../examples/recognition-record-pilot.ttl)
illustrates synthetic validity periods. A publication date in the
[DarkSky history example](../examples/darksky-history-oake-pilot.ttl)
does not by itself establish the effective date or expiry of a recognition.

## Evaluate a bounded interval

For an interval with precise, comparable endpoints, require start < end.
Use `time:hasBeginning` and `time:hasEnd` to link to instants expressed
with `time:inXSDDateTimeStamp`. For a query instant t, the interval contains t
exactly when **start ≤ t < end**. Represent a point event as an instant.

At 2026-01-01T00:00:00Z in the synthetic examples, configuration 1 has
ended and configuration 2 has begun. Deployment B replaces deployment A.
Network participation A has ended, but participation B only begins on
2026-03-01. The January query therefore returns no network match.
A query at 2026-01-01T01:00:00+01:00 gives the same results.

| Example | Query |
| --- | --- |
| [Configurations](../examples/allsky-configurations.ttl) | [Configuration at a date](../queries/instrument-configuration.rq) |
| [Deployments](../examples/allsky-deployments.ttl) | [Deployment at a date](../queries/instrument-deployment-at-date.rq) |
| [Participation](../examples/network-participation.ttl) | [Network at a date](../queries/network-participation-at-date.rq) |

Adjacent intervals may share a boundary. Overlapping records can be valid
for concurrent roles or networks. Check exclusivity for the specific
relationship before treating an overlap as an error.

## Preserve the precision of the evidence

- Prefer UTC (`Z`) for known instants. An explicit numeric offset is also
  valid. Compare instants after accounting for their offsets.
- Preserve a calendar date as `xsd:date` when only the day is known.
  Do not invent a midnight timestamp or silently convert an inclusive
  calendar end date to an exclusive instant.
- Preserve a local timestamp without an offset as `xsd:dateTime` until
  the time zone is documented. Avoid ordering it against UTC instants.
- Keep unknown bounds absent. A missing end alone cannot establish that
  a deployment is ongoing. If a source confirms activity on a particular
  date, preserve the source and date without extrapolating future validity.

The [TESS-W example](../examples/tess-stars1523.ttl) and
[Allsky example](../examples/allsky-kersaint-plabennec.ttl) both give
deployment starts at day precision. The TESS-W result timestamps lack
offsets, while the Allsky result timestamp specifies UTC. These examples
are separate from the synthetic timelines used for boundary tests.

## Interpret missing results

The three queries above require both bounds. An incomplete interval may
remain in the graph even though the query omits it. An empty result means
that no matching bounded record was found. It does not prove inactivity.
These queries do not infer missing dates or classify ongoing deployments.

Run the [regression tests](../tests/test_temporal_conventions.py) from the
repository root with the project test dependencies installed.

```sh
python -m unittest discover -s tests -p test_temporal_conventions.py
```
