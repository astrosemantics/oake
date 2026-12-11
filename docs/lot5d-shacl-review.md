# Lot 5D — Candidate SHACL application profiles

Status: experimental, pending execution with pySHACL in CI.

The profiles are based on the consolidated repository snapshot of 2026-12-11 17:58 and the Lot 5BC multilingual candidate. No TBox terms or pilot assertions have been changed. The profiles use [W3C SHACL](https://www.w3.org/TR/shacl/) and are not normative constraints on SOSA, IVOA or WMO data in general.

| Profile | Required locally | Optional / partial information |
| --- | --- | --- |
| Participation | One participant, one typed network, source IRI | Role, validity |
| Recognition programme | Administrator and source IRI | Recognition type |
| Recognition award record | One programme, one recipient and source IRI | Type, rating, awarder, activity, validity |
| Validity interval | If supplied, at most one interval per record; typed interval and timestamped instants if endpoints supplied | Missing interval or bounds |
| Observation | Sensor and at least one result (structured or simple) | Observed property, feature of interest, timestamp |
| Deployment | At least one deployed system | Platform, dates and location |

These cardinalities apply to the selected pilot profile. A record represents one participation or award for one recipient; multiple recipients can have separate records. Unknown dates remain unknown; a source snapshot date is not the date of legal effect. External identifiers may be referenced without importing their graphs, although class constraints require local type evidence where specified. No remote resource is dereferenced in the tests. No requirement for full publication-ready observation metadata is asserted.

Positive fixtures cover Allsky, TESS, WMO and Dark Sky. Negative fixtures remove required relations or replace an IRI by a literal. Chronological order of explicit validity bounds is tested separately using SPARQL: begin must be strictly before end, consistent with the half-open interval convention. This is not a SHACL-SPARQL constraint.

The tests deliberately do not infer label withdrawal from absence in a dataset, check actual geographic containment or claim completeness of OBSF/OBSI. These tasks remain separate.

Local validation limitation: installing pySHACL 0.30.1 was unsuccessful in the execution environment. RDFLib parsing and SPARQL checks can be run with the explicit local opt-out `OAKE_SKIP_SHACL=1`; the normal GitHub Actions workflow must install pySHACL and run the complete suite without that flag. Meta-SHACL and the actual SHACL positive/negative validations remain pending until the normal run succeeds.
