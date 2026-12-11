# TESS / STARS4ALL ecosystem pilot

Status: non-normative candidate for OAKE v0.1.0; source review on 2026-12-11.
Allsky remains a co-priority pilot. This is an additive graph, not a change to the TBox.

## Identity and provenance

- STARS4ALL H2020 project: grant 688135, 2016-01-01 to 2018-12-31, DOI 10.3030/688135. [CORDIS](https://cordis.europa.eu/project/id/688135).
- [STARS4ALL Foundation](https://foundation.stars4all.eu/) sustains project results, including the TESS network. Distinct from the time-limited research project and the network itself.
- [UCM GUAIX](https://guaix.fis.ucm.es/tess/) publishes model descriptions, registration and data links; its [history page](https://guaix.fis.ucm.es/tess/node/2) attributes the original 2011 TESS design to Cristóbal García, for remote amateur observatories.
- The [TESS models page](https://guaix.fis.ucm.es/tess/models), posted 2024-04-03, gives the purchasing contact jzamorano@fis.ucm.es and documents the four models. This is a source-specific contact, not a claim of responsibility for every device or dataset.
- TESS here means Telescope Encoder and Sky Sensor, not the NASA space mission.

## Catalogue and model semantics

[SAREF4ENVI v2.1.1](https://saref.etsi.org/saref4envi/v2.1.1/#s4envi-TESS) defines `s4envi:TESS` as a `saref:DeviceKind`, broader kind `s4envi:Photometer`. [SAREF core v4.1.1](https://saref.etsi.org/core/v4.1.1/) provides `saref:hasDeviceKind`, `saref:hasModel`, `saref:hasVersion` and `saref:hasRevisionNumber`. Model kinds are individuals, not OWL classes. Candidate local model identifiers are kept in the example ABox; no normative vocabulary or ontology term is created. TAS is linked conservatively rather than assumed to be a subtype of a TESS photometer.

| Model | Usage / capabilities | Source |
|---|---|---|
| TESS-W | Fixed monitoring; Wi-Fi, MQTT, weatherproof housing (87 × 75 × 45 mm), pointing sensors and temperature / IR measurements | [Models](https://guaix.fis.ucm.es/tess/models) |
| TESS-P | Portable; display, Bluetooth app, pointing sensors, GPS from phone, battery / external power | [Models](https://guaix.fis.ucm.es/tess/models) |
| TAS | Automated scan of 140 sky positions; level and north-oriented mount; TESS-P app | [Models](https://guaix.fis.ucm.es/tess/models) |
| TESS-4C | Four photometric channels; selectable filters; network and local access to measurements | [TESS-4C](https://guaix.fis.ucm.es/tess/TESS-4C) |

## Versioning

Distinguish model, hardware revision, firmware release, calibration, physical device, deployment and documentation version. For TESS-4C, the UCM page posted 2025-04-15 shows a first and second hardware design; no formal version numbers or release dates are asserted. The [TESS-W firmware repository](https://github.com/cristogg/TESS-W) contains directories `tess-w-v2_0` and `tess-w-v32`; these names are software evidence, not proof of hardware revisions. See also the [TESS-V1 design page](https://guaix.fis.ucm.es/reecl/TESS-V1). Do not assign any of these revisions to stars1523 without device-specific evidence. Future revision resources can use SAREF version/revision literals when documented, `dct:isVersionOf` for model versions, and PROV-O for dated configuration evidence. A manual version does not identify a firmware or hardware version.

## Data and literature

- [STARS4ALL Zenodo community](https://zenodo.org/communities/stars4all/records): curated discovery collection. The supplied screenshot shows 77 results; this is a snapshot count, not a stable metadata assertion. Harvest records individually by DOI and preserve record-specific licenses and version relations.
- [Grafana](https://tess.dashboards.stars4all.eu/): live and historical visualisation; not asserted to be an API.
- [UCM GUAIX cloud](https://fta-cloud.fis.ucm.es/index.php/s/Gr9DAbfiX8Pdm86): monthly files per instrument, described by UCM as using IDA-IAU reporting format. Exact format specification/version and dataset licensing remain to be verified.
- [TESS photometer manual and calibration report](https://doi.org/10.5281/zenodo.1492285), 2018; [TESS-4C photometric bands](https://zenodo.org/records/13992527); [TESS network description](https://zenodo.org/records/21339335).
- Separate the catalogue, datasets, distributions, live dashboards, device firmware, manuals and scientific papers. Do not copy data or assert a common license based on public accessibility alone.

## Integration and tests

Load `examples/tess-ecosystem-pilot.ttl` with `examples/tess-stars1523.ttl` from the existing repository. The device retains its SOSA and SAREF typing and observations. The candidate `oake:ObservingNetwork` type is reused from lot 5B, without committing to a final TBox. Network participation should be represented with the candidate participation record when membership evidence and temporal information are established; no invented start date is supplied here. No new OAKE classes or properties are needed for model kinds. External IRI resolution, formal OWL/SHACL validation and complete catalogue harvesting are outside the pilot.
