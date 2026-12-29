# OAKE — Semantic Quality History

This permanent technical branch stores the historical semantic quality assessment records of OAKE.

## Purpose

The branch maintains an independent, machine-readable history of automated validation results, supporting transparency, reproducibility and long-term quality monitoring.

## Content

- `history.json`: automatically archived semantic quality validation records.

## Maintenance

This branch is maintained automatically by GitHub Actions.

It is intentionally independent from the `main` branch and must not be merged into it, synchronized with it or deleted while the archival mechanism remains in use.

Manual modification of `history.json` is discouraged.

## Related resources

- [OAKE repository](https://github.com/astrosemantics/oake)
- [Semantic Quality dashboard](https://astrosemantics.github.io/oake/ecosystem/quality.html)
