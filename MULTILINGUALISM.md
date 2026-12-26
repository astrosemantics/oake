# OAKE Multilingualism Policy

## Purpose and status

This policy implements MP11 and issue #174. It establishes the target for v0.2.0 and subsequent releases, not a claim that every translation or check is already available. English is the editorial reference for resolving semantic ambiguity, not the sole language of access.

## Supported languages

| Language | BCP 47 tag |
|---|---|
| English | `en` |
| French | `fr` |
| Spanish | `es` |
| Arabic | `ar` |
| Simplified Chinese | `zh-Hans` |
| Russian | `ru` |
| German | `de` |
| Italian | `it` |
| Portuguese | `pt` |
| Japanese | `ja` |
| Hindi | `hi` |

## Coverage requirements

All eleven languages are required for OAKE-defined class and property labels and definitions, maintained SKOS concept labels and definitions, competency questions and generated ontology documentation. Preserve stable term IRIs and CQ identifiers across languages. Use `rdfs:label` and `rdfs:comment` for OWL annotations and `skos:prefLabel` and `skos:definition` for SKOS concepts. Use UTF-8 and valid BCP 47 tags. Preserve formal identifiers, RDF syntax, query variables and code examples when translating.

Maintain an inventory of manually authored documentation and user-facing discovery metadata. The target is comprehensive access in all eleven languages, including foundational documents, usage guidance and contribution instructions. Prioritise these documents, record coverage and source revisions, and progressively translate the remaining inventory. English-only documents are transitional gaps, not completed multilingual coverage. External terms retain their authoritative identifiers and annotations; local translations must be attributed and not represented as official without evidence.

## Translation workflow

1. Establish the source meaning and stable identifier; record the source revision.
2. Consult a shared terminology glossary with definitions, preferred equivalents, context and disputed translations.
3. Translate with appropriate domain expertise or assisted tools; record method and provenance.
4. Review semantic equivalence, terminology, grammar, script, directionality and cultural clarity. Preserve distinctions such as observation versus observing activity, instrument versus deployment, and uncertainty versus missing data.
5. Record reviewer, review date, source revision and status; reopen review when meaning changes.

Use explicit statuses: missing, draft, machine-assisted/unreviewed, human-reviewed, validated, outdated. Human review and domain validation are distinct where different expertise is required. Never imply that machine output has been independently reviewed. A correction in one language must trigger assessment of affected translations, not automatic changes to identifiers.

## Measurement and validation

For each artefact and language, report required items, present non-empty items, missing items, outdated items and review status. Calculate completeness as present required items divided by required items; report review coverage separately. Exclude external annotations from OAKE-owned denominators and document scope. Check duplicate preferred labels where SKOS requires uniqueness per language, malformed tags, placeholders, inconsistent terminology and mismatched CQ identifiers. Automated checks cannot establish semantic or linguistic equivalence.

Validate generated documentation for all eleven languages, navigation, Unicode rendering, Arabic right-to-left layout, non-Latin scripts and appropriate language metadata. Preserve existing discovery mechanisms documented in [FAIR assessment methodology](docs/fairness/methodology.md). Test generated outputs as well as source annotations.

## Release and governance

The v0.2.0 workstream must inventory coverage, establish a baseline and implement reproducible checks. Required semantic content must have complete language coverage before release under this policy; unresolved linguistic review or manual-documentation gaps must be disclosed with scope, risk, owner and follow-up. Do not label unreviewed content as validated. Material mistranslations affecting semantics must be corrected before publication. The maintainer coordinates review and seeks native-language and domain contributors without assuming their availability.

See [modelling principles](MODELLING_PRINCIPLES.md), [quality assurance](QUALITY_ASSURANCE.md) and [governance](GOVERNANCE.md).
