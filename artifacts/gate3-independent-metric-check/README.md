# Work Bundle: Independent Validation Metric Check

Accenture 1D Contract Review Challenge

## Outcome

Recalculate the keyword and TF-IDF classification metrics independently from the exported validation rows.

## Source and provenance

Primary source: [`notebooks/gate3_independent_metric_check.ipynb`](https://github.com/Break-Through-Tech/Accenture-1D-contract-review-challenge/blob/main/notebooks/gate3_independent_metric_check.ipynb). This report describes the inspected main-branch notebook and its saved outputs. Proposed packaging revision: `799cf116cba44c6c87444d3b70f9191720d6fdc5`; confirm that the notebook and dependencies match that revision before finalizing.

## Work completed and methodology

Load the validation CSV, exclude mask=1 rows, count TP, FP, FN and TN separately for each baseline, calculate precision, recall and F1, then average category F1 values without weighting.

## Recorded results

The saved notebook reports 49,620 total rows and 49,292 usable rows across both baselines.

| Baseline | TP | FP | FN | TN | Micro F1 | Macro F1 |
|---|---:|---:|---:|---:|---:|---:|
| Keyword | 893 | 352 | 449 | 22952 | 0.690375 | 0.672964 |
| TF-IDF | 987 | 308 | 355 | 22996 | 0.748578 | 0.711664 |

These results agree with the recorded Gate 3 evaluation metrics.

## Supporting files and evidence

Include the primary notebook and relevant environment specifications, together with the following dependencies and evidence:

`reports/gate3_evaluation/validation_rows.csv`; evaluation summary and category results for comparison.

This inventory is provisional until the committed paths and data-sharing restrictions are checked. Preserve repository-relative paths in `files/`.

## Verification and reproduction

Run the six notebook cells from the notebooks directory and compare the counts and metrics with the evaluation report.

Record actual commands, environment versions, exit status and results in `verification.json`. Record file sizes and SHA-256 hashes in `manifest.json`. Verify the Git source bundle and snapshot consistency against the declared revision.

## Limitations

This checks metric arithmetic on exported predictions, not independent model inference, bootstrap intervals or official-test authorization. Reviewer identity and sign-off are not established.

## Handoff status

- [x] Report drafted from inspected notebook evidence.
- [ ] Source revision and complete dependency inventory confirmed.
- [ ] Source snapshots and Git bundle generated and verified.
- [ ] Independent execution and verification recorded.
- [ ] Manifest generated and integrity checked.

Status: draft; artifact completion and milestone acceptance are not asserted.
