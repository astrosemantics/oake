# OAKE documentation tooling

Experimental localization resources for WIDOCO 1.4.26, plus the OAKE editorial post-processing script used for the 0.1.1 documentation.

## Contents

- `i18n/lode/`: five additional XML language files (ar, hi, ja, ru, zh).
- `i18n/widoco/`: matching Java properties files.
- `oake-widoco-content.py`: editorial post-processing of the generated HTML, currently specific to OAKE 0.1.1 and the local working layout. It does not modify RDF files.
- `licenses/`: upstream license texts for WIDOCO and LODE.

## Provenance and status

The localization files are new translations derived from the English resources distributed with WIDOCO 1.4.26 (https://github.com/dgarijo/Widoco/tree/v1.4.26), which incorporates LODE (https://github.com/essepuntato/LODE). WIDOCO is distributed under Apache-2.0; LODE's upstream repository carries the ISC license. The localization additions are intended to be distributed under Apache-2.0, retaining upstream notices and the LODE license where applicable. These are experimental OAKE additions, not an official WIDOCO release. Linguistic review remains necessary.

Generation of the 11 languages has been tested locally, including a separate Chinese generation using a temporary copy with `zh` in place of `zh-Hans`. The canonical ontology must retain `zh-Hans`. Do not distribute the temporary RDF files as official OAKE distributions. Arabic RTL and other presentation adjustments are not yet integrated into this script.

The automated build and GitHub Pages deployment are not yet included. The post-processing script needs to be generalized for future releases before enabling automatic deployment.
