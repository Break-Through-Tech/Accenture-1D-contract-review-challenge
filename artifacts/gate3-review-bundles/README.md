# Work Bundle: Core Category Review Bundles

Accenture 1D Contract Review Challenge

## Outcome

Prepare five review bundles covering ten categories using representative training-only source excerpts.

## Source and provenance

Primary source: [`notebooks/review_bundles.ipynb`](https://github.com/Break-Through-Tech/Accenture-1D-contract-review-challenge/blob/main/notebooks/review_bundles.ipynb). This report describes the inspected main-branch notebook and its saved outputs. Proposed packaging revision: `799cf116cba44c6c87444d3b70f9191720d6fdc5`; confirm that the notebook and dependencies match that revision before finalizing.

## Work completed and methodology

Analyze category support, positive contracts and context groups, annotation lengths and semantic overlap. Group related categories, filter positive excerpts by category-specific length and clean boundaries, and use distinctiveness and similarity analysis to support example selection. Select five positives and five negatives per category.

## Recorded results

The notebook records 50 positive and 50 negative examples, with 100 exported examples total. The five category pairs are assignment/control, expiration/renewal, licensing, exclusivity/non-compete and capped/uncapped liability.

## Supporting files and evidence

Include the primary notebook and relevant environment specifications, together with the following dependencies and evidence:

`data/splits/train.json` and the exported review examples (confirm exact export paths from the pinned notebook before packaging).

This inventory is provisional until the committed paths and data-sharing restrictions are checked. Preserve repository-relative paths in `files/`.

## Verification and reproduction

Re-run the selection from the frozen training split and check ten categories, five pairs, five positives and five negatives per category, source provenance and exported row counts.

Record actual commands, environment versions, exit status and results in `verification.json`. Record file sizes and SHA-256 hashes in `manifest.json`. Verify the Git source bundle and snapshot consistency against the declared revision.

## Limitations

Representative examples are not a random evaluation sample. Human review approval and exact export inventory remain to be confirmed.

## Handoff status

- [x] Report drafted from inspected notebook evidence.
- [ ] Source revision and complete dependency inventory confirmed.
- [ ] Source snapshots and Git bundle generated and verified.
- [ ] Independent execution and verification recorded.
- [ ] Manifest generated and integrity checked.

Status: draft; artifact completion and milestone acceptance are not asserted.
