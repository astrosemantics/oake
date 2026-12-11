# Knowledge Graphs

This directory contains thematic RDF knowledge graphs (ABoxes)
describing the astronomical knowledge ecosystem.

## Thematic knowledge graphs

| Knowledge graph | Scope | Status |
| --- | --- | --- |
| [Allsky](allsky/) | Allsky camera networks and deployments | Under development |
| [TESS-W](tess-w/) | STARS4ALL sky brightness monitoring networks | Under development |
| [Dark Sky](dark-sky/) | Dark sky recognition programmes, designated places and awards | Under development |

## Architecture

Knowledge graphs are maintained independently of the OAKE
ontology (TBox) and reuse:

- OAKE ontology modules;
- controlled vocabularies;
- existing semantic standards;
- external identifiers and semantic resources.

Each knowledge graph may have its own release cycle,
provenance, licensing and maintenance process.

## Quality and FAIR principles

Knowledge graphs should provide:

- persistent identifiers;
- documented data sources and provenance;
- explicit licensing information;
- SHACL validation;
- versioning and update information;
- links to external resources whenever appropriate.

## Publication

Knowledge graphs may be published independently as RDF
datasets and exposed through SPARQL endpoints.

Consolidated RDF distributions may be generated from selected
knowledge graphs and the OAKE ontology.

The architecture is designed to support additional knowledge
graphs, including those maintained by external contributors
and organisations.

## Examples

Demonstration datasets and validation fixtures are maintained
separately in the [examples directory](../examples/).
