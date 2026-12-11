# Contributing to OAKE

OAKE welcomes contributions from professional, amateur and participatory astronomy.

## Workflow

1. Open an issue describing the use case, semantic gap or proposed correction.
2. Check the existing modelling principles, requirements and semantic alignments.
3. Prefer reuse of established resources over introducing new terms.
4. Submit a focused pull request with examples, provenance and relevant competency questions.
5. Run the quality checks before requesting review.

## Local checks

Use Python 3.11 and run from the repository root:

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
cffconvert --validate
```

GitHub Actions runs these checks on pull requests and pushes to main.
The tests cover Turtle parsing, SPARQL syntax and three example regressions,
deprecated SSN terms in RDF and queries, and basic relative Markdown paths.
External URLs, Markdown anchors and OWL reasoning are not checked.
SHACL semantic validation is pending explicit shape-to-fixture mappings.

Do not publish personal information without an appropriate basis.
Document sources, licensing and uncertainty when integrating external data.
