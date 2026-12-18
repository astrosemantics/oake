# Observation provenance

Load the indicated Turtle files from [examples](../../examples/) into the same default graph and execute the corresponding SPARQL 1.1 SELECT query. No reasoning or network access is required.

| Query | Input files | Expected answer |
| --- | --- | --- |
| [Allsky image](allsky-image.rq) | `allsky-kersaint-plabennec.ttl` | Three inputs with roles. Configuration, exposure (0.000768 s) and gain (0). |
| [TESS-W measurements](tess-measurements.rq) | `tess-stars1523.ttl` | Three measurements linked through the RDF description to CSV line 141 and the file checksum. |
| [Temperature difference](tess-temperature-difference.rq) | `tess-stars1523.ttl` and `tess-temperature-difference.ttl` | One comparison. Ambient minus sky temperature equals 16.68 K. |

The last query checks the RDF values. A false match indicates disagreement with the stored result. An empty answer can indicate a missing link, a different unit or a different example identifier. The query displays the recorded checksum without recomputing it from the original CSV. The TESS-W time has no specified UTC offset.

Run the offline checks from the repository root with the development dependencies installed.

```sh
python -m unittest discover -s tests -p 'test_provenance_queries.py' -v
```
