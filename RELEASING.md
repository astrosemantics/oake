# Releasing OAKE

Use this guide to publish a stable OAKE release from `astrosemantics/oake`.
Follow the [versioning and release policy](GOVERNANCE.md#versioning-and-release-policy).
Replace `X.Y.Z` with the chosen version. Enter it without the leading `v` in version fields.

**To rehearse without publishing**, keep **Preview only** or **Check release readiness only** selected.
Preparation previews a proposed version. The other workflows read the version already on `main`.
A preview leaves the repository unchanged, so it cannot pass a proposed version to the next workflow.

| Stage | Manual action | Expected result |
| --- | --- | --- |
| [Prepare](#1-prepare-the-release) | Review the preview, create the branch and open a pull request (PR) | Reviewed release metadata on `main` |
| [Publish](#2-publish-the-github-release) | Preview, then explicitly confirm publication | Public GitHub release, tag and three RDF assets |
| [Archive](#3-verify-zenodo-and-merge-the-doi) | Verify the Zenodo record and open the DOI PR | Version DOI in `CITATION.cff` on `main` |
| [Document](#4-verify-documentation-and-persistent-links) | Check the deployment and public links | Published WIDOCO documentation and versioned files |

For every manual run, open [Actions](https://github.com/astrosemantics/oake/actions), select the workflow,
click **Run workflow** and choose `main`. Start a fresh run when inputs or the commit change.

## 1. Prepare the release

Check that the intended changes are on `main`, the GitHub–Zenodo integration is active for OAKE,
and the proposed tag and release branch are unused. Review changes to classes, properties,
axioms and identifiers before deciding compatibility, including for 0.x releases.

Open [Prepare OAKE release](https://github.com/astrosemantics/oake/actions/workflows/prepare-release.yml).

| Input | Value |
| --- | --- |
| New version | A higher `X.Y.Z` consistent with the release policy |
| Release date | `YYYY-MM-DD`. A blank field uses the current date in Paris. Use an explicit date to reproduce a preview across midnight. |
| Backward compatibility | `compatible` only after verification. Use `undecided` for preview only. `omit-assertion` removes the previous compatibility assertion without declaring incompatibility. |
| Optional new Zenodo version DOI | **Leave blank** for this procedure. The publication workflow expects Zenodo to assign the version DOI after publication. |
| Preview only | Keep checked for the first run. |

If incompatibility is established, document the breaking changes and review the required
`owl:incompatibleWith` assertion separately before publication. The preparation options do not add it.

1. Inspect the `prepare` summary. Check the version IRI, previous version, compatibility, dates, citation and distribution URLs.
   A pending version DOI is expected. Preserve the [concept DOI](https://doi.org/10.5281/zenodo.25158233).
2. Run again with the reviewed inputs, a definite compatibility choice and **Preview only** unchecked.
   The `create-branch` job creates `release/vX.Y.Z`. Use the summary link to open a PR into `main`.
3. Review the canonical Turtle source, [CITATION.cff](CITATION.cff), [CHANGELOG.md](CHANGELOG.md)
   and the five regenerated RDF distributions in [dist](dist/).
4. Edit the changelog on the release branch. Keep one dated heading in the form `## [X.Y.Z] - YYYY-MM-DD`.
   Include substantive notes below it, describe compatibility and migration steps, and keep deferred changes under
   `[Unreleased]`. The publication workflow takes its release notes from this section.
5. Review the final diff and wait for the required `owl-validation` and `quality` checks and the RDF comparison.
   Resolve failures before merging the PR. Verify that `main` now contains the intended version.

A change to `CITATION.cff` on `main` triggers the documentation workflow. At this stage
**Waiting** for a version DOI is expected. No deployment is needed yet.

## 2. Publish the GitHub release

Open [Publish OAKE release](https://github.com/astrosemantics/oake/actions/workflows/publish-release.yml).

1. Enter `X.Y.Z`, keep **Preview only** checked and leave confirmation blank.
2. In the `verify` summary, review the source commit, release notes and SHA-256 checksums for
   `oake.ttl`, `oake.rdf` and `oake.jsonld`. A skipped `publish` job is expected in preview.
   An existing tag blocks publication even if the preview succeeds.
3. **Public action.** When ready, start a fresh run with the same version, uncheck **Preview only**
   and enter exactly `PUBLISH vX.Y.Z` with the actual version substituted.
   The workflow creates the tag and publishes the release with its assets. Do not use **Re-run jobs** to publish.
4. Open [GitHub Releases](https://github.com/astrosemantics/oake/releases). Confirm that the release is public,
   the tag points to the reviewed commit and all three assets are present.

## 3. Verify Zenodo and merge the DOI

The GitHub–Zenodo integration archives the release. The
[Sync OAKE Zenodo DOI](https://github.com/astrosemantics/oake/actions/workflows/sync-zenodo-doi.yml)
workflow checks for the record after a successful publication. It skips publication previews.
Indexing may take longer than the workflow's retry window.

1. Check the `lookup` summary. Confirm the GitHub tag, Zenodo version and concept DOI
   `10.5281/zenodo.25158233`. The new version DOI must differ from the concept DOI and the previous version DOI.
2. If the DOI was missing, open the `review-branch` summary link and create a PR from
   `ci/zenodo-doi-vX.Y.Z` into `main`. The workflow leaves PR creation to the maintainer.
3. Verify that only the top-level `doi` field is added to `CITATION.cff`, with the concept DOI preserved
   under `identifiers`. Open the DOI link and verify the archived version. Merge after the checks pass.

For a manual check, keep **Preview only** selected. **Already synchronized. No changes.** means
the existing DOI was verified. If a valid addition is previewed and no review branch exists,
start a fresh sync run with **Preview only** unchecked to create it.
The DOI commit belongs on `main` after publication. Leave the published tag unchanged.

## 4. Verify documentation and persistent links

Merging the DOI change triggers [Publish OAKE documentation](https://github.com/astrosemantics/oake/actions/workflows/widoco-pages.yml).
Inspect the job results. A successful readiness check alone does not establish that the site was deployed.

- [ ] The readiness summary says **Ready** for the intended version and DOI.
- [ ] Both `build` and `deploy` succeeded. For a manual deployment, first run with **Check release readiness only**
      selected, then start a fresh run with it unchecked once ready.
- [ ] The [documentation](https://astrosemantics.github.io/oake/) shows the correct version and citation.
      Check the language selector and RDF download links.
- [ ] The [stable W3ID](https://w3id.org/astrosemantics/oake/) and `https://w3id.org/astrosemantics/oake/X.Y.Z`
      resolve as intended. Check a previous version as well.
- [ ] Under `https://astrosemantics.github.io/oake/X.Y.Z/`, verify `ontology.ttl`, `ontology.owl`
      and `ontology.jsonld`. Check the version IRI in the downloaded RDF.
- [ ] The version DOI resolves to the correct archive. Record relevant FAIRness findings in [FAIRNESS.md](FAIRNESS.md).

## Recovery

| Situation | Safe next step |
| --- | --- |
| Preparation branch already exists | Inspect its PR and diff. Reuse the branch if appropriate. Never overwrite an existing release tag. |
| Main advanced | Review the new changes and start a fresh preview from `main`. If a tag already exists, inspect the release first. |
| Publication failed after tag creation | Inspect the tag commit, draft or public release, uploaded assets and Zenodo record. Reconcile the partial publication before continuing. Never move or delete the tag to force a retry. |
| Zenodo record missing or API unavailable | Check the integration and archive status. Once indexed, retry **Sync OAKE Zenodo DOI** in preview. Avoid publishing the release again. |
| DOI mismatch or duplicate records | Stop and compare the tag, record version, parent DOI and citation. Resolve the discrepancy before merging or deploying. |
| Documentation waiting or skipped | Read the readiness summary. Verify the release, DOI and manual check-only setting. Retry from current `main` after resolving the cause. |

## Maintenance release 0.1.4

The branch `release/0.1.4` is an explicit exception to the main-only procedure above.
Do not merge the v0.2.0 development branch into it. Preparation is local.
Push the reviewed branch and wait for OWL validation and quality checks.
Dispatch Publish OAKE release from `release/0.1.4`, version `0.1.4`, preview first.
After publication, dispatch Sync OAKE Zenodo DOI manually from that same branch
(preview first). Open the DOI review PR with base `release/0.1.4`, not `main`.
After merging, dispatch Publish OAKE documentation from `release/0.1.4`
(check-only first). The github-pages environment must permit that branch.
Do not deploy an older release over a newer public release.
The default-branch automatic DOI and FAIRness workflows are not redirected by
this exception; verify the FAIR assessments separately and reconcile main later.
