# O'FAIRe gap analysis — issue #198

Baseline: OAKE 0.1.3, observed 2026-12-23, from [normalized assessment](../../data/fairness/latest.json). Score 342.25 / 405 assessable (84.51%); theoretical maximum 478 (71.60%); evaluator reported 71%. FOOPS! 24/24.

## Assessable question gaps

| Question | Score / inferred MAX1 | Gap | Decision / follow-up |
|---|---:|---:|---|
| F4Q1 | 4 / 6 | 2 | Verify genuine additional library registrations; do not duplicate records. |
| F4Q2 | 0 / 10 | 10 | Portal reports LOV domain without the path expected by inspected evaluator code; request catalogue mapping correction. |
| A1Q3 | 18 / 24 | 6 | Local HEAD tests followed redirects and returned HTTP 200 with all five requested MIME types; evaluator discrepancy remains unresolved. |
| I1Q5 | 0 / 4 | 4 | Inverse distribution links exist on distribution subjects; regression test added. Investigate portal extraction, not artificial inverse assertions. |
| I2Q1 | 0 / 5 | 5 | Full imports of PROV-O, OWL-Time, SKOS and ORG failed local DL checks. PROV-O STAR module passed local profile, import loading and reasoning; redistribution licence and public resolution pending. Local experiment da1ce3a; no public import. |
| I2Q7 | 3.25 / 5 | 1.75 | Inspected evaluator averages matched vocabulary weights; maximum configured weight 0.75. Preserve current namespaces and genuine reuse. |
| R1Q2 | 2 / 3 | 1 | No deprecated core term identified; do not invent an obsolete parent. |
| R1.2Q2 | 4 / 6 | 2 | No invalidation of active ontology established; retain genuine provenance. |
| R1.2Q8 | 0 / 2 | 2 | Funding not established; confirm with maintainer before declaring any funding. |
| R1.3Q1 | 0 / 10 | 10 | No verified external project use or endorsement established; defer to evidence. |
| R1.3Q2 | 0 / 20 | 20 | Inspected evaluator uses selected community groups; no unsupported membership claim. |

Question-level inferred MAX1 sums to 406, not the aggregate 405; question gaps total 63.75, aggregate gap 62.75. Do not combine these denominators.

## Unsupported questions

F3Q1, F4Q3, I2Q3, I2Q5, I3Q1, I3Q2, R1Q3, R1Q4, R1Q5, R1Q6, R1.2Q5. Assess independently; zero evaluator credit does not establish non-compliance.

## Evidence and limitations

Local experiments and portal response inspections were performed during issue #198. Raw API responses and ROBOT logs are not bundled here; the deployed evaluator revision was not established. The inspected public implementation is [O'FAIRe](https://github.com/agroportal/fairness). The Plant Ontology benchmark reported 373.33; its import criterion scored 5/5 for two import modules. This is comparative evidence, not a target or proof of equivalent scope. No score increase is claimed. See [methodology](methodology.md).
