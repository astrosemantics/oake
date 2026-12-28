# Linking the stars1523 pilot to STARS4ALL evidence

Issue #206. The reviewed operator pilot and API evidence remain independent inputs. The offline integration creates a new union graph with a qualified sensor confirmation, not an owl:sameAs assertion between an inventory record and a physical sensor. The exact identifier stars1523 must resolve to one inventory record; missing or duplicate matches fail closed. No other identifier is promoted to a sensor. The link cites the pilot's local-settings evidence and operator report. This is a case-specific reviewed mapping, not a general identity rule.

Run from the repository root with Python, RDFLib and PySHACL installed:

```sh
python -m scripts.stars1523_link --input PRIVATE_SNAPSHOTS --output NEW_PRIVATE_DIRECTORY
python -m unittest discover -s tests -p 'test_stars1523_link.py'
```

The CLI validates the union using the existing connector shapes before writing. The output is private and publication_allowed remains false. Original source graphs are unchanged. No live request is made. Calibration values remain separate claims; no equivalence between C1 and zero_point is asserted. The pilot URNs remain provisional. The union is a query view, not a named-graph federation service. Do not commit raw snapshots or generated network output pending provider permission.
