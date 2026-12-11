# Lot 5E — Preliminary OWL structural review

The candidate is unchanged from Lot 5D (832 RDF triples, four locally declared classes, eleven locally declared object properties). RDFLib 7.5.0 parses it; the new structural regression test checks disjoint local class/property declaration sets, URI-valued domain/range and superclass/superproperty references, and absence of anonymous OWL restrictions or imports. These are limited RDF checks, not a formal OWL profile assessment or reasoning result.

## Findings and release gates

- The candidate uses five externally defined classes in logical axioms: `prov:Entity`, `prov:Activity`, `org:Organization`, `skos:Concept`, `time:Interval`, and one external superproperty `time:hasTime`. Their declarations are not present in the file; there are no `owl:imports`. For a self-contained OWL 2 DL release, assess explicit external declarations or a deliberately selected import closure. Do not redefine external terms or import experimental OBSF/OBSI wholesale.
- External metadata predicates have no explicit annotation-property declarations in the candidate. Verify their intended use and compatibility with external declarations before making changes; indiscriminately declaring every metadata predicate as an annotation property can conflict with existing object/data property semantics. Distinguish the OWL ontology header from a rich RDF metadata graph if needed.
- `rdfs:domain` and `rdfs:range` imply types, not validation restrictions. Keep application completeness in SHACL. The shared `validDuring` and `recognitionType` properties have no restrictive domain; do not introduce multiple domains to model a union.
- No restrictions or disjointness axioms are added. This does not prove consistency of the ontology or of a closure including reused terms.
- A formal profile checker and reasoner are not installed locally. Do not mark OWL 2 DL or consistency as passed. SHACL execution is independently pending because `pyshacl` is not installed here; it remains a required CI dependency.

## Reproducible formal checks (not executed here)

Using a locally installed, pinned release of ROBOT (record its version in the release log):

```sh
robot validate-profile --input ontology/core/oake.ttl --profile DL --output owl-profile.txt
robot reason --input ontology/core/oake.ttl --reasoner hermit --output /tmp/oake-reasoned.owl
```

Review all profile violations and the reasoner output; never publish the inferred file as a replacement for the authored source without review. If the RDF header and the logical ontology require separate profiles, document and test both distributions and their intended equivalence of domain axioms. The authoritative source remains the authored Turtle.

References: W3C OWL 2 Structural Specification (https://www.w3.org/TR/owl2-syntax/); ROBOT profile validation (https://robot.obolibrary.org/validate-profile.html) and reasoning (https://robot.obolibrary.org/reason.html).
