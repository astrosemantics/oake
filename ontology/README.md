# Ontology

This directory contains the OWL ontology modules developed within OAKE.

The ontology is organised into:

- a stable conceptual core;
- independent domain-specific modules;
- ontology imports and alignments.

The ontology implementation follows the OAKE Modelling Principles.

`oake.ttl` is the canonical source, including descriptive metadata. The section
marker separates the logical core for automated ROBOT checks. The build generates
`dist/oake-core.ttl` for those checks; it is not an independent source or release
distribution. Full-distribution OWL 2 DL remediation remains a separate task.
