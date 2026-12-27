# OAKE Quality Assurance Policy

## Purpose and status

This policy implements MP18–MP20 and issue #175. OAKE seeks genuine FAIRness and sound ontology engineering, not score optimisation. It builds on existing automation without replacing it. The v0.2.0 milestone establishes a documented baseline, traceable requirements and progressively implemented checks; this policy does not certify current compliance.

## Scope and evidence

Assess ontology modules, vocabularies, mappings, validation profiles, queries, distributions, documentation and integration graphs separately. Maintain a requirements register with identifier, source and version, applicability, rationale, artefact scope, assessment method (automated, manual or hybrid), evidence, status, owner and follow-up. Use statuses compliant, partially compliant, non-compliant, not assessed and not applicable (with justification). Record assessment date and artefact version. Distinguish policy requirements from recommendations and evaluator-specific checks.

Evaluate applicable FAIR semantic artefact recommendations and ontology engineering practices (including FAIRsFAIR guidance, W3C standards, LOT/NeOn methods and ontology pitfall checks) before adopting them. These are candidate references, not claims of conformance. Record exact references and applicability in the register.

## Existing infrastructure

The [contribution guidelines](CONTRIBUTING.md) document RDF, SPARQL, SHACL, citation and relative-link checks, OWL 2 DL profile validation with ROBOT and core consistency checking with HermiT. The [FAIR assessment methodology](docs/fairness/methodology.md) documents daily evaluator collection, regression tests, normalization, version checks, historical archiving and dashboard regeneration. [FAIRNESS.md](FAIRNESS.md) is generated automatically and must not be edited manually. Preserve its scripts, workflows, history and charts. Evaluator scores are independent and are not release gates.

## Quality dimensions and evidence

| Dimension | Required evidence or assessment |
|---|---|
| Findability | Persistent identifiers, metadata, citation, registry and discovery checks |
| Accessibility | Identifier resolution, content negotiation, distribution availability, access conditions |
| Interoperability | Reuse rationale, versioned dependencies, mapping evidence, logical compatibility |
| Reusability | Licence, provenance, documentation, examples, version history and scope |
| Logical quality | Syntax, declared OWL profile, consistency, unsatisfiable named classes and unintended entailments |
| Requirements | CQ traceability, reproducible queries, expected results and coverage gaps |
| Graph quality | Scoped SHACL profiles, source attribution, identity evidence, temporal/spatial qualification |
| Multilingualism | Coverage by language and artefact, review status, rendering and terminology checks |
| Publication | Equivalent RDF distributions, stable identifiers, version metadata, links and reproducible generation |
| Sustainability | Governance, maintenance responsibilities, archived releases and documented decisions |

## Requirements and regression testing

Maintain a matrix for all 50 existing competency questions without renumbering them. For each CQ record its scope, relevant terms and mappings, reference query or justified alternative test, fixtures, expected results, test status and limitations. Distinguish semantic expressibility from available data and execution success. Document unsupported requirements rather than silently dropping them. Use representative positive and negative fixtures where applicable; clearly mark synthetic data. Test cross-graph discovery with independent source boundaries and documented mappings.

Assess logical consistency and satisfiability separately. Check unintended inferences and semantic changes against the previous release. SHACL validates scoped data expectations, not truth or identity; missing data under open-world semantics is not a negative fact. Do not impose application-specific completeness constraints universally. Evaluate ontology pitfalls and dependency changes with documented rationale.

## FAIR assessment and continuous improvement

Retain O'FAIRe and FOOPS! results, denominators, observation dates and evaluator limitations as described in the existing methodology. Assess unsupported and non-automatable criteria independently using evidence. Investigate discrepancies, indexing delays and service failures before attributing changes to the ontology. Do not introduce imports, equivalence axioms or metadata solely to improve scores. Assess graph FAIRness and scientific data quality independently of ontology scores; neither establishes adoption.

## Release gates

The following target gates apply to v0.2.0 and subsequent releases. Record implementation status and evidence for each; proposed checks must not be described as already automated.

| Gate | Decision rule |
|---|---|
| Integrity | Required syntax, profile, consistency, distribution and applicable regression checks pass; no known unintended unsatisfiable named classes |
| Requirements | All 50 existing CQs assessed for v0.2.0; supported scope demonstrated; material gaps explicitly resolved or release scope reconsidered |
| Graph validation | Applicable profiles and reference fixtures pass; cross-graph demonstration reproducible for v0.2.0 |
| Multilingual | Required semantic content complete in eleven languages; review limitations disclosed under the multilingual policy |
| Publication | Version, citation, licence, identifiers, distributions and relative links verified; archived release and DOI verified at publication |
| FAIR evidence | Applicable requirements assessed or explicitly recorded as not assessed with rationale and follow-up; no numerical score threshold |
| Review | Maintainer decision recorded, material changes and limitations documented; external review sought where relevant |

Mandatory integrity failures, material semantic errors, broken required identifiers and missing required semantic translations block release. Other unresolved items require a documented risk assessment, owner, rationale and follow-up; an exception must not be presented as compliance. Verify post-publication resolution and archive availability separately from pre-release checks. If a required check is not automated, provide reproducible manual evidence or defer release.

## Implementation and responsibilities

Establish the v0.1.3 baseline, inventory existing checks and identify gaps before changing workflows. Prioritise meaningful risks, implement checks incrementally, preserve historical evidence and record changes in issues and pull requests. The maintainer coordinates release decisions under [governance](GOVERNANCE.md); domain experts and independent reviewers contribute as available. External graph publishers retain responsibility for their content. Record review scope and avoid implying independent validation where none occurred.

Related policies: [modelling principles](MODELLING_PRINCIPLES.md), [multilingualism](MULTILINGUALISM.md), [semantic architecture](docs/semantic-architecture.md), [roadmap](ROADMAP.md).

The [OBO-inspired review](docs/fairness/obo-principles-review.md) records the adapted principles and term-quality regression checks introduced for v0.1.4. These checks complement, rather than replace, semantic and linguistic review.

### v0.1.4 logical validation boundary

The canonical source contains both logical axioms and descriptive RDF metadata. The generated logical projection is the input to ROBOT OWL 2 DL validation and HermiT reasoning; the complete RDF distributions are subject to RDF round-trip and applicable SHACL checks. No OWL 2 DL conformance claim is made for the complete metadata graph. The reasoned-core output check supplements ROBOT by detecting missing named OAKE classes and explicit bottom-class entailments. Reviewed external declarations and import decisions are covered by regression tests; see the [engineering review](docs/fairness/engineering-review.md).
