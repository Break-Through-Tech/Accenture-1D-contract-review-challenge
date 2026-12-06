# Work Bundle: TF-IDF Baseline

Accenture 1D Contract Review Challenge

## Outcome

Train and select a reproducible TF-IDF plus LinearSVC baseline for the ten Core Categories.

## Source and provenance

Primary source: [`notebooks/tf_idf_baseline.ipynb`](https://github.com/Break-Through-Tech/Accenture-1D-contract-review-challenge/blob/main/notebooks/tf_idf_baseline.ipynb). This report describes the inspected main-branch notebook and its saved outputs. Proposed packaging revision: `799cf116cba44c6c87444d3b70f9191720d6fdc5`; confirm that the notebook and dependencies match that revision before finalizing.

## Work completed and methodology

Normalize text using NFKC, case folding, quote/dash mapping and whitespace collapsing. Fit vectorizers only on training text. Train separate LinearSVC classifiers per category, excluding masked rows. Compare min_df values 2 and 5 with C values 0.1, 1 and 10. Select thresholds on unmasked validation pairs and choose the configuration by macro-F1.

## Recorded results

All six configurations are recorded as completed. The selected configuration is min_df=2, C=10.0, with macro-F1 0.711664, micro precision 0.762162, recall 0.735469 and micro-F1 0.748578. The notebook records successful reconstruction of validation margins and detections from the saved model for all ten categories.

## Supporting files and evidence

Include the primary notebook and relevant environment specifications, together with the following dependencies and evidence:

`notebooks/text_normalization.py`, four train/validation chunk and label CSVs in `data/gate3/`, `reports/tf_idf_baseline/` including `selected_model.json`, `selected_model.npz`, configuration and category results, threshold searches and validation margins.

This inventory is provisional until the committed paths and data-sharing restrictions are checked. Preserve repository-relative paths in `files/`.

## Verification and reproduction

Reproduce all six configurations, verify saved array hashes, reconstruct the scorer without labels, compare margins at atol=1e-10 and rtol=1e-8 and require exact detection agreement.

Record actual commands, environment versions, exit status and results in `verification.json`. Record file sizes and SHA-256 hashes in `manifest.json`. Verify the Git source bundle and snapshot consistency against the declared revision.

## Limitations

The saved notebook results are not a fresh rerun. Training and threshold selection must not use official-test data.

## Handoff status

- [x] Report drafted from inspected notebook evidence.
- [ ] Source revision and complete dependency inventory confirmed.
- [ ] Source snapshots and Git bundle generated and verified.
- [ ] Independent execution and verification recorded.
- [ ] Manifest generated and integrity checked.

Status: draft; artifact completion and milestone acceptance are not asserted.
