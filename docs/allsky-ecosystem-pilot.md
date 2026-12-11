# Allsky ecosystem — interoperability pilot

Status: non-normative, additive pilot for OAKE v0.1.0; source review dated 2026-12-11.

## Reference resources

| Source | Role |
| --- | --- |
| [Thomas Jacquin — All Sky Camera](https://www.thomasjacquin.com/all-sky-camera/) | Original project description, dated 2016-02-05. The author describes a Raspberry Pi-based camera for sharing views of the sky and aurora events. |
| [AllskyTeam/allsky](https://github.com/AllskyTeam/allsky) | Current source-code repository; MIT licence for the source code. |
| [Allsky Map](https://www.thomasjacquin.com/allsky-map/) | Discovery map of registered installations; not an exhaustive census of all all-sky cameras. |
| [Allsky documentation](https://allskyteam.github.io/allsky/) | Technical reference; identifies Thomas Jacquin as original author and the Allsky Team as the collaborative maintainer. |
| [Map documentation](https://allskyteam.github.io/allsky/allsky_guide/howtos/allsky_map.html) | Opt-in registration, updates and expiry of stale map records. |
| [Repository tags](https://github.com/AllskyTeam/allsky/tags) | Candidate source for release identifiers and version history. |

The 2016 date is the publication date of the original project article, not an asserted software release date or the legal creation date of any organisation. The legal status and governance of any Allsky foundation remain to be verified. No foundation is asserted in this pilot.

## Modelling decisions

Distinguish the project, original author, maintaining team, upstream software, source code, map application, individual observing system, physical components, deployed software, release and map registration. The map is a discovery source rather than evidence of physical ownership, network participation dates or current operational status. Do not equate map registration identifiers, device serial numbers and persistent observing-system IRIs. The MIT software licence does not establish a licence for map records, photographs or observation products.

The [pilot graph](../examples/allsky-ecosystem-pilot.ttl) supplements the existing Allsky example using the same local resource IRIs. It uses Schema.org, Dublin Core, FOAF and PROV-O. It does not redefine instrument, deployment or observation classes. The existing SOSA/SSN and SAREF patterns remain unchanged. IVOA and WMO controlled vocabulary terms may classify documented measurements or phenomena; the presence of a camera is not sufficient evidence that all such phenomena are measured by it.

## Cross-graph use case

The existing Allsky Kergreach and TESS-W stars1523 examples use a shared observing-place IRI. The test suite verifies that both devices can be discovered by joining their deployment locations, without introducing new OAKE properties. This is a local example join, not a worldwide inventory or evidence of simultaneous observations.

## Next steps

Verify the scope and persistence of map registration IDs, access conditions for machine-readable map data, and rights for reuse. Record software releases independently of installed configurations, retaining historical versions when supported by evidence. Do not harvest private operator details or precise private-site locations without an appropriate publication basis. No bulk harvesting or live status assertions are included in this pilot.
