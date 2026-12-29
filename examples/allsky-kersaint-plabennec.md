# AllSky Kersaint-Plabennec — OAKE modelling case study

## Purpose

This document is a non-normative OAKE modelling case study based on a
real operational AllSky installation.

The objective is not to define an OAKE-specific model for AllSky systems.
Instead, the case study is used to test whether existing semantic
resources can represent, in a coherent way:

- a complete observing system assembled from several physical components;
- the camera used as an observational sensor;
- the optical lens and other non-sensor components;
- the computing device and software involved in acquisition and publication;
- the deployment of the system at a physical place;
- the production of images and other data products;
- public access to those products;
- and the spatial and temporal relationships between the installation and
  other observing systems located at the same site.

This case complements the `stars1523` TESS-W case study by focusing on a
more composite observational system.


## Real-world installation

The installation used in this case study is an AllSky system (currently unavailable)
located at Kersaint-Plabennec, Brittany, France.

Current known information:

- **system:** AllSky installation
- **camera:** ZWO ASI678MC
- **lens:** 2.5 mm fisheye lens
- **computer:** Raspberry Pi 5 Model B, 16 GB
- **software:** Allsky
- **permanent mast deployment:** late September 2026 (approximate)
- **public image access:** [endpoint withheld]
- **deployment place:** the same site as the TESS-W `stars1523` deployment
- **public location precision:** municipality
- **field of view:** not yet characterised precisely

The AllSky and TESS-W devices are physically separated by approximately 60 cm. At the spatial precision used by the current examples, they
should therefore reuse the same place resource rather than create two
artificially distinct geographical entities.


## Modelling questions

This case study should answer the following questions.

1. What should be represented as the complete AllSky observing system?
2. What should be represented as the sensor within that system?
3. How should the ZWO ASI678MC camera body be distinguished from the
   complete AllSky installation?
4. How should the 2.5 mm fisheye lens be represented?
5. How should the Raspberry Pi be represented?
6. How should the Allsky software be represented?
7. How should part-whole and subsystem relationships be represented?
8. How should the system deployment be represented?
9. How should the deployment reuse the same place as `stars1523`?
10. How should the operational start date be represented?
11. How should the field of view be represented without assuming a 180°
    coverage that has not been measured?
12. How should generated images be represented?
13. How should the public web endpoint be related to the physical system
    and its data products?
14. Which semantics are already provided by existing standards?
15. Which semantic gaps, if any, remain for OAKE?


## Semantic decomposition

The real-world installation can be decomposed into several complementary
dimensions.

```text
AllSky observing system
│
├── camera
│   └── ZWO ASI678MC
│
├── optics
│   └── 2.5 mm fisheye lens
│
├── computing
│   └── Raspberry Pi 5 Model B, 16 GB
│
├── software
│   └── Allsky
│
├── deployment
│   ├── Kersaint-Plabennec shared observing place
│   ├── permanent mast deployment late September 2026 (approximate)
│   └── field of view not yet characterised
│
├── observations / acquisitions
│   └── sky images
│
└── publication
    └── public AllSky web endpoint
```


## Candidate semantic resources

| Modelling dimension | Candidate semantic resources | Preliminary role |
|---|---|---|
| Complete observing system | SOSA/SSN, SAREF, SAREF4SYST | represent the assembled functional system |
| Camera body | SAREF, SOSA/SSN | represent the individual camera and its sensor role |
| Camera type | SAREF device-kind semantics, astronomy-specific vocabularies | classify the camera independently from brand/model |
| Lens | SAREF / generic physical-resource semantics | represent a physical optical component |
| Computing device | SAREF | represent the Raspberry Pi as a device |
| Software | PROV-O, schema/software vocabularies to investigate | represent acquisition and publication software |
| System composition | SAREF / SAREF4SYST / SOSA/SSN | represent components and functional subsystems |
| Temporal configuration | PROV-O, complemented by SAREF/SAREF4SYST and OWL-Time where needed | represent successive time-bounded configurations without changing system identity |
| Deployment | SOSA/SSN | represent the installation at the observing place |
| Place / geometry | GeoSPARQL | reuse the Kersaint-Plabennec place resource |
| Time | SOSA/SSN, OWL-Time | represent operational and deployment periods |
| Field of view | astronomy-specific / imaging vocabularies to investigate | represent measured angular coverage |
| Image acquisition | SOSA/SSN | represent observation/acquisition activity |
| Acquisition parameters | IVOA Provenance Data Model, SOSA/SSN | represent exposure time, gain and other parameters used during an acquisition |
| Image characterisation | IVOA ObsCore, FITS/WCS | represent exposure metadata, image dimensions, spatial coverage, field of view, resolution and orientation |
| Image product | PROV-O, DCAT and media/data vocabularies | represent generated images and collections |
| Public access | DCAT and web-service vocabularies | represent access to published products |
| Provenance | PROV-O | connect system, activity, software and generated products |
| External identifiers | Domain-specific identifier properties; Schema.org `identifier` / `PropertyValue` where generic structured identifiers are needed | distinguish knowledge-graph identity from source-specific identifiers |


## Complete AllSky system

The complete AllSky installation should be distinguished from the
individual camera.

Conceptually:

```text
AllSky system
├── camera → ZWO ASI678MC
├── lens → 2.5 mm fisheye lens
├── computer → Raspberry Pi 5
├── software → Allsky
└── deployment → Kersaint-Plabennec
```

The complete system is the functional configuration that performs the
sky-imaging activity.

The ZWO ASI678MC alone should therefore not be treated as synonymous with
the complete AllSky installation.


## Camera

The ZWO ASI678MC is an individual physical camera.

Its representation should distinguish:

```text
individual resource    the actual installed camera
equipment type         astronomical / imaging camera
manufacturer           ZWO
product model          ASI678MC
functional role        sensor within the AllSky system
```

The camera is a strong candidate for representation as a
`saref:Sensor` and `sosa:Sensor` when its observational role is being
described.

Manufacturer and product model information should remain distinct from
the camera-type classification.


## Lens

The 2.5 mm fisheye lens is a physical optical component of the
installation.

It should not automatically be represented as a `sosa:Sensor` or
`sosa:System`.

The lens contributes to the optical characteristics of the complete
system, including its field of view, but its semantic identity should
remain distinct from the camera body and from the complete AllSky system.

The case study should investigate whether a generic part-whole relation
is sufficient or whether a more specific optical-component relation is
available from an existing semantic resource.


## Computing device

The Raspberry Pi 5 Model B, 16 GB, is a physical computing device used
within the installation.

It is not itself the astronomical sensor.

Its role is operational: acquisition control, image processing,
generation of derived products and publication.

SAREF is a candidate for the device-level description, while its exact
functional relationship with the AllSky system should be tested using
SAREF4SYST or another suitable system-composition model.


## Software

The Allsky software should be represented independently from the physical
Raspberry Pi on which it runs.

The model should distinguish:

```text
software
from
computing device
from
physical observing system
```

Potential semantic requirements include:

- software identity;
- software version;
- execution on a computing device;
- role in image acquisition;
- role in image processing;
- role in publication;
- provenance of generated images.

The most appropriate reusable software vocabulary should be investigated
before introducing any OAKE-specific software class or property.


## Identifiers and resource identity

The identity of the AllSky observing system in the OAKE knowledge graph
should be distinguished from identifiers assigned by external technical
systems.

The stable OAKE example URI:

```text
https://w3id.org/astrosemantics/oake/examples/allsky/allsky-kersaint-plabennec
```

identifies the persistent observing system used in this case study. Its
identity should not depend on the current Raspberry Pi, the Allsky
software installation, the camera serial number or an identifier assigned
by the Allsky Map infrastructure.

Several identifiers may coexist, each with a different scope:

```text
persistent OAKE URI
    → identity of the observing system in the knowledge graph

Allsky Map machine_id
    → technical identifier associated with the Allsky Map publication /
      software installation context

camera serial number
    → manufacturer identifier of the individual ASI678MC camera

computer identifiers
    → identifiers of the Raspberry Pi or operating-system installation
```

These identifiers should not be treated as interchangeable.

A change of Raspberry Pi or a reinstallation of the Allsky software may
change a technical installation identifier without necessarily changing
the identity of the astronomical observing system represented by OAKE.

Conversely, replacing the physical camera may change the identifier of
the sensor while the persistent identity of the complete AllSky station
may remain unchanged.

For generic external identifiers, Schema.org provides
`schema:identifier`, whose value may be a `schema:PropertyValue`. This
allows the identifier scheme or source to be stated separately from the
identifier value.

A conceptual pattern is:

```turtle
ex:some-resource
    schema:identifier [
        a schema:PropertyValue ;
        schema:propertyID "identifier scheme or source" ;
        schema:value "identifier value"
    ] .
```

Where a domain-specific vocabulary already provides an appropriate
identifier property, that property should be preferred. For example,
SAREF provides `saref:hasIdentifier` for devices.

An external identifier should only be attached directly to the OAKE
resource when it genuinely identifies the same real-world entity. If an
identifier instead identifies a software installation, registration,
catalogue record or publication entry, that intermediate resource should
be represented separately and carry its own identifier.

The Allsky Map `machine_id` should therefore remain optional in this case
study until its exact scope for the local installation has been verified.

This distinction is intended to remain generalisable to other OAKE use
cases, including TESS, FRIPON, OBSI, OBSF and external catalogues.


## System composition

This case is intended to test the difference between:

- a physical component;
- a functional subsystem;
- a sensor;
- a generic device;
- and the complete observing system.

Not every component should be forced into `sosa:System`.

For example:

```text
ZWO ASI678MC       → sensor / subsystem candidate
Raspberry Pi       → computing device / subsystem candidate
fisheye lens       → physical optical component
Allsky software    → software resource
AllSky assembly    → complete observational system
```

SAREF and SAREF4SYST should be evaluated for generic composition and
system/subsystem relationships.

SOSA/SSN `hasSubSystem` should only be used where the component being
linked is itself meaningfully a system.


## Shared observing place

The AllSky installation and the TESS-W `stars1523` deployment are located
at the same observing place for the purposes of the current OAKE
examples.

The same place resource should therefore be reused.

Conceptually:

```text
Kersaint-Plabennec observing place
├── TESS-W stars1523 deployment
└── AllSky deployment
```

Public location is limited to the municipality; no point geometry is published.

The separation of approximately 60 cm between the physical devices is below
the spatial resolution relevant to the current examples.

The model should avoid creating a new `Place` merely because a second
device is deployed there.


## Deployment

The AllSky deployment should be represented independently from the
complete system.

Known temporal information:

```text
permanent mast deployment → late September 2026 (approximate)
```

A deployment pattern should allow the system to be moved, replaced or
reconfigured in the future without changing the identity of the place or
necessarily the identity of every component.

Conceptually:

```text
AllSky deployment
├── deployed system → AllSky observing system
├── place → Kersaint-Plabennec observing place
├── start → late September 2026 (approximate)
└── end → open / not specified
```

SOSA/SSN is the preferred starting point for this deployment pattern.

A change in the technical configuration of the AllSky system does not
necessarily imply a new deployment.

For example, replacing the fisheye lens while keeping the same camera,
observing system and deployment place should be represented as a change
of system configuration rather than automatically as a new sensor
deployment.

The modelling should therefore distinguish:

- the persistent identity of the observing system;
- its deployment at a place;
- and successive technical configurations valid during particular
  periods.

This is particularly important for optical components because a lens
replacement may change field of view, angular coverage and image
characteristics without changing the identity of the camera or the
deployment place.

Conceptually:

```text
AllSky observing system
│
├── deployment
│   └── Kersaint-Plabennec, since late September 2026 (approximate)
│
└── configurations
    ├── configuration A
    │   ├── camera → ZWO ASI678MC
    │   ├── lens → current 2.5 mm fisheye lens
    │   └── validity → exact bounds unknown
    │
    └── configuration B
        ├── camera → ZWO ASI678MC
        ├── lens → future replacement lens
        └── validity → from replacement date
```

The exact semantic resource to use for representing temporally valid
technical configurations has been investigated against SAREF/SAREF4SYST,
SOSA/SSN and PROV-O.

SAREF and SAREF4SYST provide useful semantics for the composition and
topology of the system, but they do not by themselves provide a generic
pattern for identifying successive time-bounded configurations of the
same evolving system.

SOSA/SSN `Deployment` should remain reserved for the arrangement of
systems and platforms for observational use. A component replacement
does not automatically imply a new deployment when the observing system
remains deployed at the same place.

PROV-O provides a suitable generic pattern for representing successive
time-bounded views of the same evolving thing. In particular,
`prov:specializationOf` can relate a configuration-specific entity to the
persistent system identity. PROV explicitly supports using multiple
entities with fixed attributes to describe a thing whose relevant
attributes change over time.

The preferred working pattern for this case study is therefore:

```text
persistent AllSky system
│
├── deployment
│   └── Kersaint-Plabennec, since late September 2026 (approximate)
│
└── temporal specializations
    ├── configuration 1
    │   ├── prov:specializationOf → persistent AllSky system
    │   ├── lens → current 2.5 mm fisheye lens
    │   ├── generation time → unknown
    │   └── prov:invalidatedAtTime → replacement date
    │
    └── configuration 2
        ├── prov:specializationOf → persistent AllSky system
        ├── lens → future replacement lens
        └── prov:generatedAtTime → replacement date
```

Successive configurations may additionally be related using
`prov:wasRevisionOf` when the later configuration is understood as a
revision of the earlier one.

If the replacement operation itself needs to be described, it can be
represented as a `prov:Activity` that uses relevant existing components
and generates the new configuration-specific entity.

This pattern avoids introducing an OAKE-specific `Configuration` class
while preserving the distinction between:

- persistent system identity;
- deployment;
- composition;
- configuration valid during a particular period;
- and the activity that caused a configuration change.

OWL-Time may complement PROV-O when richer interval relationships are
required, but is not necessary merely to state the generation and
invalidation times of a configuration-specific entity.


## Field of view

The installation should not currently be described as having a 180°
field of view.

The AllSky label describes the intended observing configuration but does
not by itself prove an exact angular coverage.

The field of view should therefore remain:

```text
OPEN / not yet characterised
```

until it is calculated, measured or obtained from authoritative optical
specifications.

The future representation should distinguish where necessary:

- horizontal field of view;
- vertical field of view;
- diagonal field of view;
- circular image coverage;
- useful sky coverage after masking or obstruction.

This is a vocabulary and data-modelling question rather than a reason to
introduce an OAKE-specific field-of-view property prematurely.


## Image acquisition

The principal observational product of the AllSky installation is a sky
image.

The feature of interest is the sky observed from Kersaint-Plabennec. The observed
property is its appearance across the camera field of view
(`ex:sky-appearance`, an example-local instance of `sosa:Property`).
The image is the observation result. This description makes no claim
about calibrated sky brightness, cloud cover or detected phenomena.

The first RDF implementation distinguishes:

```text
sensor / observing configuration
    ↓ performs
observation / acquisition
    ↓ generates
image result / digital resource
```

A real acquisition has now been used to test this pattern:

```text
time      → 2026-09-14 06:50:56 UTC
exposure  → 768 µs (0.768 ms)
gain      → 0
result    → AllSky image
```

SOSA/SSN provides the generic observation model and links the acquisition
to the sensor, feature of interest, result and observation time.

The resulting image should remain a distinct digital resource. PROV-O can
represent its generation by the acquisition activity, while image- and
dataset-oriented standards can provide additional metadata.

Acquisition settings such as exposure time and gain should not be
introduced as OAKE-specific properties.

The IVOA Provenance Data Model provides a suitable conceptual model for
representing parameters associated with an activity configuration.
SOSA/SSN may provide complementary execution-input semantics where
appropriate.

Image-level characterisation should reuse astronomy standards wherever
possible. In particular:

- IVOA ObsCore can provide concepts for exposure time, spatial coverage,
  field of view, spatial resolution and image dimensions;
- FITS/WCS provides the established astronomical framework for describing
  pixel-to-sky geometry, projection, orientation, scale and rotation.

The RDF integration pattern between these resources and SOSA/SSN remains
to be tested before acquisition parameters are represented as structured
RDF in the example.


## Public image access

The endpoint is withheld to respect the public location policy.

A service URL should not be treated as the identity of the physical camera or
the AllSky system.

The intended distinction is:

```text
physical system
    ↓ produces
images / data products
    ↓ exposed through
public web access
```

A future example should investigate DCAT or another suitable service
description mechanism for representing public access.

The public endpoint may expose current images, archives or derived
products, but these should remain semantically distinct from the service
through which they are accessed.


## Relationship with the TESS-W case study

The AllSky and TESS-W case studies are intentionally complementary.

```text
Kersaint-Plabennec observing place
│
├── TESS-W deployment
│   └── stars1523
│
└── AllSky deployment
    └── composite AllSky observing system
```

The TESS-W case tests a relatively self-contained sensor producing
numerical observations.

The AllSky case adds:

- several physical components;
- system composition;
- software;
- image products;
- public web access;
- optical characteristics;
- and a more explicit distinction between sensor and complete
  observational system.

Together they provide an initial test of whether OAKE can describe
heterogeneous resources deployed at the same real-world observing place.


## Preliminary mapping summary

| Real-world element | Preliminary semantic approach | Status |
|---|---|---|
| Complete AllSky installation | SOSA/SSN + SAREF/SAREF4SYST | ALIGN / OPEN |
| ZWO ASI678MC individual camera | SAREF + SOSA/SSN sensor role | ALIGN |
| Camera type | shared equipment/instrument vocabulary | OPEN |
| Manufacturer ZWO | organisation/product semantics | ALIGN / OPEN |
| Product model ASI678MC | product-model semantics | ALIGN / OPEN |
| 2.5 mm fisheye lens | generic physical-resource/component semantics | OPEN |
| Raspberry Pi 5 | SAREF device semantics | ALIGN |
| Allsky software | software vocabulary to investigate | OPEN |
| Part-whole relationships | SAREF / SAREF4SYST / SOSA/SSN | ALIGN / OPEN |
| Successive technical configurations | PROV-O `specializationOf`, generation/invalidation; composition via SAREF/SAREF4SYST | ALIGN |
| AllSky deployment | SOSA/SSN | REUSE |
| Kersaint-Plabennec observing place | shared GeoSPARQL place with stars1523 | REUSE |
| Deployment start date | SOSA/SSN temporal property | REUSE |
| Field of view | existing optical/imaging terminology to investigate | OPEN |
| Image acquisition | SOSA/SSN | ALIGN |
| Image data product | PROV-O / DCAT / media vocabularies | ALIGN / OPEN |
| Public web endpoint | DCAT / service description | ALIGN / OPEN |
| Provenance | PROV-O | REUSE |
| External / technical identifiers | Domain-specific properties or Schema.org structured identifiers | ALIGN / OPEN |


## Semantic gaps to test

This case study should not assume that OAKE-specific terms are required.

The first implementation should test whether existing semantic resources
can represent the installation adequately.

Potential gaps to investigate include:

1. a reusable controlled term for an AllSky camera or AllSky imaging
   system;
2. the semantic distinction between camera body, optical component and
   complete observing system;
3. generic part-whole relationships for passive optical components;
4. representation of software within the observing configuration;
5. representation of optical characteristics such as field of view;
6. the relationship between observation, image result and published image
   resource;
7. representation of a continuously updated public AllSky endpoint;
8. operational status and configuration changes over time;
9. validate the PROV-O specialization pattern for successive system
   configurations when components such as lenses, cameras or computing
   equipment are replaced, including whether `prov:wasRevisionOf` and a
   reconfiguration activity are needed in representative cases.
10. verify the scope and persistence of external technical identifiers,
    including the Allsky Map `machine_id`, and determine whether each
    identifier belongs to the observing system, a physical component or
    an external registration/software installation.
11. determine the RDF integration pattern between SOSA/SSN observations
    and IVOA Provenance Data Model activity-configuration parameters for
    acquisition settings such as exposure time and gain;
12. determine how IVOA ObsCore and FITS/WCS metadata should complement
    the RDF description of AllSky image products without duplicating
    established astronomy data models.


## Expected next step

A first RDF/Turtle implementation now exists for this case study and has
been extended with one real AllSky image acquisition.

The current example already tests:

- a persistent AllSky system identity;
- a time-bounded technical configuration;
- the ZWO ASI678MC camera;
- the 2.5 mm fisheye lens;
- the Raspberry Pi;
- the Allsky software;
- deployment at the shared Kersaint-Plabennec observing place;
- a real image acquisition;
- the generated image as a distinct digital resource;
- and public web access.

The next iteration should focus on acquisition and image
characterisation metadata.

Priority should be given to:

- testing the integration of SOSA/SSN with the IVOA Provenance Data Model
  for acquisition parameters such as exposure time and gain;
- evaluating IVOA ObsCore for image and observation characterisation;
- evaluating FITS/WCS for spatial coverage, orientation and projection;
- characterising the actual field of view of the current camera/lens
  configuration;
- and continuing to avoid OAKE-specific terms where existing astronomy
  standards provide suitable semantics.

A future change of lens will provide an additional real-world test of the
temporal-configuration pattern based on PROV-O specializations.

Operator update (2026-12-29): indoor and window trials took place in summer 2026; permanent mast installation followed in late September. The system has been unavailable since early December; a connection issue is suspected, not confirmed. See the [documentary graph](../knowledge-graphs/allsky/kersaint-plabennec.ttl).
