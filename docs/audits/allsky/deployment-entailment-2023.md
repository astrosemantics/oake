# Does the legacy SSN mapping intentionally entail sosa:deployedSystem for a hosting platform?

OAKE #167, T13.2f. Reproduction for discussion with the SOSA/SSN editors.

In the [pinned W3C core modules](https://github.com/w3c/sdw-sosa-ssn/tree/e6f4ed1e0575dcf781c68271760f2bb1f1f60854/ssn/rdf/ontology/core),
a deployment linked only to a hosting platform via `sosa:deployedOnPlatform`
also acquires a `sosa:deployedSystem` link to that platform under OWL RL.
A query listing deployed systems can therefore return a mast even when the
data provider supplied only its hosting role. No OAKE axioms are involved.

## Reproduction

Run `python test_deployment_entailment_2023.py` with
[the six-triple fixture](deployment-entailment-minimal.ttl) beside the script.
Tested with RDFLib 7.5.0 and owlrl 7.1.4. No network access is needed.
Query the asserted graph, then the materialized graph. The answer changes
from false to true.

```sparql
PREFIX ex: <https://example.org/oake/audit167/t132f/>
PREFIX sosa: <http://www.w3.org/ns/sosa/>
ASK { ex:deployment sosa:deployedSystem ex:mast }
```

Starting from `ex:deployment sosa:deployedOnPlatform ex:mast`, the following
is one sufficient derivation. The steps follow the five axioms in fixture order.

| Step | Derived triple | Rule |
| --- | --- | --- |
| 1 | `ex:deployment sosa:deployedAsset ex:mast` | Subproperty |
| 2 | `ex:mast sosa:hasDeployment ex:deployment` | Inverse |
| 3 | `ex:mast ssn:hasDeployment ex:deployment` | Equivalent property |
| 4 | `ex:deployment ssn:deployedSystem ex:mast` | Inverse |
| 5 | `ex:deployment sosa:deployedSystem ex:mast` | Equivalent property |

Sources in the pinned revision are
[sosa-common.ttl](https://github.com/w3c/sdw-sosa-ssn/blob/e6f4ed1e0575dcf781c68271760f2bb1f1f60854/ssn/rdf/ontology/core/sosa-common.ttl#L623-L638)
and [ssn-deprecated.ttl](https://github.com/w3c/sdw-sosa-ssn/blob/e6f4ed1e0575dcf781c68271760f2bb1f1f60854/ssn/rdf/ontology/core/ssn-deprecated.ttl#L212-L228).
All 63 proper subsets of this fixture fail to entail the target. Other
derivations in the full corpus remain possible.

## Independent module checks

In the OAKE audit directory, run `python test_deployment_entailment_2023.py --corpus`
after populating `reference-ontologies/sosa-ssn-2023/` with the pinned files.
Only the initial data triple is added to each union. Imports are not followed.
The reduced unions are diagnostic controls.

| Modules | Target inferred |
| --- | --- |
| sosa-common | No |
| sosa-common + sosa-deprecated | No |
| sosa-common + ssn-deprecated | Yes |
| All except ssn-deprecated | No |
| All 12 | Yes |

The inference follows from the tested axioms. This result alone establishes
neither an OWL inconsistency nor a specification defect. It concerns this
revision only. Is the equivalence between legacy `ssn:hasDeployment` and
the broader `sosa:hasDeployment` intended here? Would the more specific
`sosa:systemDeployment` better preserve the legacy inverse relationship?
