# Validation shapes

These provisional OAKE v0.1.0 application profiles are independent of the TBox. They express local data quality requirements, not universal OWL axioms.

- [core-pilot.ttl](core-pilot.ttl): participation, recognition, provenance and optional validity intervals.
- [observation-pilot.ttl](observation-pilot.ttl): minimal SOSA observation and deployment descriptions for the Allsky, TESS and WMO pilot graphs.

Use the explicit fixtures in `tests/test_shacl_pilots.py`. The profiles do not require external RDF imports, and missing dates or optional classification data are not inferred. The separate SPARQL check rejects reversed or zero-length fully specified validity intervals.

Run `python -m pip install -r requirements-dev.txt` and `python -m unittest discover -s tests -v`. CI runs pySHACL with Meta-SHACL enabled and no inference. These checks do not establish OWL 2 DL consistency or completeness of the competency questions.
