# Contributing to OAKE

OAKE welcomes contributions from professional, amateur and participatory astronomy.

## Workflow

1. Open an issue describing the use case, semantic gap or proposed correction.
2. Check the existing modelling principles, requirements and semantic alignments.
3. Prefer reuse of established resources over introducing new terms.
4. Submit a focused pull request with examples, provenance and relevant competency questions.
5. Run the quality checks before requesting review.
6. Document affected CQ identifiers, modelling principles, reuse decisions, compatibility and known limitations.
7. For semantic changes, provide relevant reference queries, fixtures and expected results; for translations, record language coverage and review status.

Consult the [quality assurance policy](QUALITY_ASSURANCE.md), [multilingual policy](MULTILINGUALISM.md) and [governance framework](GOVERNANCE.md). New requirements are implemented progressively under issues #173–#175; do not claim a check is automated until it exists.

## Local checks

Use Python 3.11 and run from the repository root:

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
cffconvert --validate
```

GitHub Actions runs automated quality and validation checks
on pull requests and pushes to main.

These checks include:

- RDF syntax validation.
- SPARQL syntax and regression tests.
- SHACL validation of pilot datasets.
- Detection of deprecated SSN terms.
- Basic relative Markdown link validation.
- Citation metadata validation.
- Generation of RDF distributions (including Turtle, RDF/XML and JSON-LD).
- OWL 2 DL profile validation using ROBOT.
- OWL core ontology consistency checking using HermiT.

External URLs and Markdown anchors are not automatically validated by the documented basic link check. Verify new links manually, including case-sensitive relative paths. Do not edit the generated [FAIRness dashboard](FAIRNESS.md) manually; consult its [methodology](docs/fairness/methodology.md).

Do not publish personal information without an appropriate basis.
Document sources, licensing and uncertainty when integrating external data.
