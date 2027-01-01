# Chelmsford Skies — operator review

**31 December 2026 | Draft for Trevor's review | Not approved for publication**

Thank you for sharing the history and technical details of Chelmsford Skies. We have prepared a description of your station for the OAKE project (Ontology for the Astronomical Knowledge Ecosystem). The purpose is to show how an astronomical observing station can be documented over time, even when its equipment and software change.

Please check the following summary. For each numbered item, you can reply **Confirmed**, **Correction needed** (with the correction), or **Unknown**. You need not repeat information already supplied. The references in parentheses identify entries in our internal inventory, so that corrections can be traced. This is a factual review, not a request to assess the ontology or certify the scientific quality of the observations.

## 1. Station identity

| Item | Proposed description | Your response |
|---|---|---|
| 1.1 | The public name is Chelmsford Skies; the public location is Chelmsford, Essex, UK. (CS-002,052) | |
| 1.2 | Mk I and Mk II represent the same observing station and continuing observing system, despite changes in equipment and mast. (CS-001,053–054) | |
| 1.3 | We use an internal project identifier for the station, not an identifier officially assigned by you. | |

## 2. Historical evolution

| Item | Proposed description | Your response |
|---|---|---|
| 2.1 | Mk I began operating around February 2015, using a soil-pipe enclosure. (CS-005,007) | |
| 2.2 | By 25 June 2015 the roll-off-roof observatory was operational and the all-sky camera entered full-time use. It supported decisions about opening the roof; bespoke automation could initiate necessary shutdown while you slept. (CS-006,013–015) | |
| 2.3 | Mk II replaced Mk I in October 2026. Mk I had failed dew control and a cracked dome but continued capturing images. No significant interruption was reported. (CS-017,055–058) | |
| 2.4 | Public-facing station imagery began with Mk II and INDI-AllSky; private viewing existed earlier. (CS-012,059) | |

We have not assumed uninterrupted acquisition, exact fault dates, exact handover dates or a particular number of installations/deployments.

## 3. Instrumentation

| Item | Proposed description | Your response |
|---|---|---|
| 3.1 | Mk I used a QHY5L-II monochrome camera and 180° fisheye optics. (CS-008–009) | |
| 3.2 | Mk II uses a QHY5L-II Colour camera, 180° fisheye optics, a redesigned weatherproof enclosure, active dew control and a new mast. (CS-018–022,054) | |
| 3.3 | The reported premium-package lens specification is 1.55 mm f/2.0, for QHY5-II and 1/2-inch CS-mount cameras. We have not assumed that the same physical lens was used in both builds. (CS-060) | |

## 4. Environmental monitoring

| Item | Proposed description | Your response |
|---|---|---|
| 4.1 | SEN0385 (SHT31), in a Stevenson screen: outdoor air temperature and relative humidity. (CS-061) | |
| 4.2 | Hydreon RG-9: rain detection, not a quantitative rainfall measurement. (CS-062) | |
| 4.3 | BME688: atmospheric pressure, as part of the internal observatory monitor. (CS-063) | |
| 4.4 | SHT41: camera enclosure temperature and humidity. (CS-064) | |
| 4.5 | A separate Netatmo weather station provides rainfall and wind information; completion of the planned wind-gauge replacement has not been established. (CS-065) | |

These are reported measurement capabilities, not a complete hardware inventory or a validation of actual readings.

## 5. Software ecosystem

| Item | Proposed description | Your response |
|---|---|---|
| 5.1 | Mk I used EZPlanetary for acquisition, with live view fed to Blue Iris for recording and remote viewing. (CS-010–012) | |
| 5.2 | Mk II uses a Dell OptiPlex 3060 Micro running Debian 13 and your development fork of INDI-AllSky. (CS-023–025,068) | |
| 5.3 | A custom exposure/gain controller addresses QHYCCD SDK gain handling on QHY5L-II cameras. (CS-026–027,071) | |
| 5.4 | ESP32 controllers support dew control and environmental monitoring. THR-Monitor integrates the outdoor temperature/humidity probe and rain detector; controllers communicate via MQTT with a broker running on the Home Assistant system. (CS-028–030,066–067) | |
| 5.5 | The reported acquisition interval is approximately 15 seconds by day and 17 seconds by night, distinct from exposure duration. INDI-AllSky database timestamps use local time; published website metadata uses UTC. (CS-069–073) | |

The deployed software revision, exact controller count and Mk I computer/OS remain unspecified.

## 6. Published products and metadata

The website provides live sky images, selected historical observations, timelapses and environmental information. Historical coverage is limited by storage. (CS-031–035,074)

We examined one response from your example nightly API endpoint for 29 December 2026, on 31 December 2026. This is a separate source of evidence from your statements. The response may subsequently change.

| Item | Proposed interpretation | Your response |
|---|---|---|
| 6.1 | The inspected response (schema 1, revision 179, base revision 178) reports six available products: keogram, panorama still, panorama timelapse, star trail, timelapse and timelapse still. Star-trail timelapse is marked not produced, outside scope. This is not evidence of a station outage. (CS-076–078,084–090) | |
| 6.2 | The camera key `main` is treated as a local identifier within the API, not a permanent station identifier. (CS-079) | |
| 6.3 | The panorama video playback rate of 25 fps is distinct from the camera acquisition interval. (CS-091) | |
| 6.4 | The panorama still's `derived_from` value matches the panorama video's reported SHA-256. Is this intended to identify the source video? (CS-092) | |
| 6.5 | Recorded coverage runs from 2026-12-29 07:24:24 UTC to 2026-12-30 07:24:23 UTC, while `closed_utc` is 2026-12-29 08:29:25 UTC and `late_rows` is true. Could you clarify what closure and late rows mean? We do not interpret closure as the final exposure time. (CS-080–083) | |

We checked the metadata representation, not the actual image/video bytes, individual exposures or environmental readings. Items 6.4 and 6.5 are optional clarification requests; unknown answers are acceptable.

## 7. Privacy and publication

We propose publishing a textual case study, a structured description of the station, a source inventory, technical validation documentation and test scripts in the public OAKE repository. The intended geographic precision is **Chelmsford, Essex, UK only**. No exact coordinates, private address, private database contents or credentials are intended for publication. The raw API response and media files are not included in the proposed public material. Public links may nevertheless permit indirect identification; please flag any link you would prefer us to omit.

Please review these permissions separately from factual corrections:

| Item | Proposed public use | Your response (Yes / No / With conditions) |
|---|---|---|
| 7.1 | Name Chelmsford Skies and use the city/county/country location above. | |
| 7.2 | Credit you as Trevor Nicholls for the information you supplied, or use another attribution you specify. | |
| 7.3 | Link to your public Allsky discussion contributions, website, mast documentation, AstroBin profile and INDI-AllSky fork. | |
| 7.4 | Include selected nightly API metadata, product status and reported checksums in the public structured example, with source attribution. No media redistribution is requested. | |
| 7.5 | Publish the corrected case-study description and structured example, inventory and supporting validation material in OAKE. Please specify any conditions, including licensing restrictions or material to exclude. | |

Proposed public source links: [Allsky discussion](https://github.com/AllskyTeam/allsky/discussions/5828), [Chelmsford Skies](https://chelmsfordskies.co.uk/), [mast documentation](https://chelmsfordskies.co.uk/allsky-mast-3d/), [AstroBin](https://www.astrobin.com/users/trevorn/), [software fork](https://github.com/trevornicholls/indi-allsky), [nightly API example](https://chelmsfordskies.co.uk/api/nightly/night/2026-12-29).

Please let us know if you would prefer a private channel for corrections. There is no need to provide precise coordinates or any other private information. Silence will not be treated as approval. We will incorporate corrections and provide the revised material for review before publication; this summary alone does not grant permission to redistribute third-party content or apply a particular licence.

Thank you again for helping us test OAKE against a real, evolving observing station.

Steven Piel — OAKE project
