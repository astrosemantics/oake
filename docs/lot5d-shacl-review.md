# Lot 5D — Candidate SHACL application profiles

Status: experimental OAKE application profiles.

The profiles are based on the consolidated repository snapshot of 2026-12-11 17:58 and the Lot 5BC multilingual candidate. No TBox terms or pilot assertions have been changed. The profiles use [W3C SHACL](https://www.w3.org/TR/shacl/) and are not normative constraints on SOSA, IVOA or WMO data in general.

| Profile | Required locally | Optional / partial information |
| --- | --- | --- |
| Participation | One participant, one typed network, source IRI | Role, validity |
| Recognition programme | Administrator and source IRI | Recognition type |
| Recognition award record | One programme, one recipient and source IRI | Type, rating, awarder, activity, validity |
| Validity interval | If supplied, at most one interval per record; typed interval and timestamped instants if endpoints supplied | Missing interval or bounds |
| Observation | Sensor and at least one result (structured or simple) | Observed property, feature of interest, timestamp |
| Observation with explicit context | Minimal observation profile plus at least one feature of interest and one observed property | Timestamp |
| Deployment | At least one deployed system | Platform, dates and location |

These cardinalities apply to the selected pilot profile. A record represents one participation or award for one recipient; multiple recipients can have separate records. Unknown dates remain unknown; a source snapshot date is not the date of legal effect. External identifiers may be referenced without importing their graphs, although class constraints require local type evidence where specified. No remote resource is dereferenced in the tests. No requirement for full publication-ready observation metadata is asserted.

Positive fixtures cover Allsky, TESS, WMO and Dark Sky. Negative fixtures remove required relations or replace an IRI by a literal. Chronological order of explicit validity bounds is tested separately using SPARQL: begin must be strictly before end, consistent with the half-open interval convention. This is not a SHACL-SPARQL constraint.

The tests deliberately do not infer label withdrawal from absence in a dataset, check actual geographic containment or claim completeness of OBSF/OBSI. These tasks remain separate.

## Validating observation context

Use [observation-pilot.ttl](../shapes/observation-pilot.ttl) alone for partial data.
For the Allsky, TESS-W and synthetic WMO examples, load it together with
[observation-context.ttl](../shapes/observation-context.ttl) into the same shapes graph.
The additional checks require explicit values of both `sosa:hasFeatureOfInterest`
and `sosa:observedProperty` on each observation. These are local completeness
rules. They do not change SOSA or the OAKE ontology. Passing these checks
does not establish the scientific accuracy of a measurement.

Run the profile tests from the repository root with the development dependencies installed.

```sh
python -m unittest discover -s tests -p 'test_shacl_pilots.py' -v
```

For each observation, the tests remove each context relation separately from a graph copy.
The minimal profile must accept the partial record and the combined profile must
report the missing relation on the correct observation. Validation uses Meta-SHACL
and no OWL imports or inference. Leave `OAKE_SKIP_SHACL` unset for validation and CI.
