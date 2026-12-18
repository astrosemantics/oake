# Checking provenance in the Allsky and TESS-W examples

The optional [SHACL profile](../shapes/provenance-pilot.ttl) targets named resources
in three examples. Load these files into one RDF graph before validating.

- [Allsky acquisition](../examples/allsky-kersaint-plabennec.ttl)
- [TESS-W measurements and source row](../examples/tess-stars1523.ttl)
- [Derived temperature difference](../examples/tess-temperature-difference.ttl)

The explicit targets make missing records detectable. Running this profile on a
partial dataset will report missing resources. For other datasets, adapt the
targets and cardinalities before use. These local rules leave the core ontology
and the minimal observation profile unchanged.

| Check | Expected evidence |
| --- | --- |
| Observation | Each of the four activities generates exactly the entity linked as its SOSA result. |
| Image inputs | At least three inputs, with matching qualified uses and explicit roles. |
| TESS-W description | References to the three measurements and a derivation link to CSV line 141. |
| Source | Row value, link to the export, CSV format and a SHA-256 identifier in the expected syntax. |
| Derived result | The subtraction activity uses the same source row declared for the difference. |

The checksum check validates syntax only. Independent verification requires the
original CSV bytes. The [SPARQL examples](../queries/provenance/README.md)
include a separate numerical comparison of the temperature difference.

From the repository root with development dependencies installed, run

```sh
python -m unittest discover -s tests -p 'test_provenance_shacl.py' -v
```

The [tests](../tests/test_provenance_shacl.py) run Meta-SHACL and check seven
deliberate errors on graph copies. No source file is modified.
